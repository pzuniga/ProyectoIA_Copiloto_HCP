"""Construye y consulta el índice local de los PDF del catálogo HCP."""

import json  # Lee el inventario de fuentes.
import re  # Reconoce nombres de descargas y palabras de la consulta.
import sqlite3  # Busca por relevancia mediante FTS5 y BM25.
import unicodedata  # Normaliza ligaduras y caracteres equivalentes.
from contextlib import closing  # Cierra archivos y conexiones incluso ante un error.
from pathlib import Path  # Resuelve las rutas de documentos.

import pypdfium2 as pdfium  # Extrae el texto nativo de cada página.
from langchain_core.documents import Document  # Conserva el fragmento junto a su referencia.
from langchain_text_splitters import RecursiveCharacterTextSplitter  # Divide sin cruzar páginas.

from src import config  # Ubica los archivos locales y el índice.
from src.glosario_pdf import expresion_ingles, terminos_ingles  # Acota las búsquedas bilingües por documento.
from src.rag_indexer import VectorStoreVacio  # Comunica un índice ausente a la API.

CATALOGO = config.RAIZ_PROYECTO / "docs/catalogo_corpus.json"
TAMANO_PDF = 1700
SOLAPAMIENTO_PDF = 220
COMUNES = set(
    "que qué del las los para por con una uno cuál cual cuáles cuales como cómo corresponde "
    "sobre según segun son hay usa usar debo debe sería puedo necesito dónde donde entre sus "
    "esta este estos estas desde hasta cuando".split()
)


def nombre_base(nombre: str) -> str:
    """Admite el sufijo numérico que añade el navegador al repetir una descarga."""
    return re.sub(r"\s*\(\d+\)(?=\.pdf$)", "", nombre.casefold())


def leer_paginas(archivo: Path, esperadas: int):
    """Comprueba la extensión del documento y conserva la numeración física del PDF."""
    with closing(pdfium.PdfDocument(archivo)) as pdf:
        if len(pdf) != esperadas:
            raise ValueError(f"{archivo.name} tiene {len(pdf)} páginas, se esperaban {esperadas}.")
        for numero, pagina in enumerate(pdf, 1):
            with closing(pagina), closing(pagina.get_textpage()) as texto:
                valor = unicodedata.normalize("NFKC", texto.get_text_bounded())
                yield numero, " ".join(valor.replace("\xad", "").replace("\x00", "").split())


def indexar_pdf() -> list[dict]:
    """Reemplaza el índice en una sola transacción si se procesan todas las fuentes."""
    fuentes = json.loads(CATALOGO.read_text(encoding="utf-8"))["fuentes"]
    archivos = list(config.CARPETA_PDF.glob("*.pdf"))
    divisor = RecursiveCharacterTextSplitter(chunk_size=TAMANO_PDF, chunk_overlap=SOLAPAMIENTO_PDF)
    config.INDICE_PDF.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(config.INDICE_PDF)) as db, db:
        db.execute("BEGIN")
        db.execute("DROP TABLE IF EXISTS fragmentos")
        db.execute("DROP TABLE IF EXISTS fuentes")
        db.execute("""CREATE TABLE fuentes (
            id TEXT PRIMARY KEY, titulo TEXT, archivo TEXT, paginas INTEGER,
            con_texto INTEGER, fragmentos INTEGER)""")
        db.execute("""CREATE VIRTUAL TABLE fragmentos USING fts5(
            texto, fuente UNINDEXED, pagina UNINDEXED, tokenize='unicode61 remove_diacritics 2')""")
        for ficha in fuentes:
            nombre = nombre_base(ficha["archivo"])
            candidatos = [a for a in archivos if nombre_base(a.name) == nombre]
            if len(candidatos) != 1:
                raise ValueError(f"Se requiere una copia de {ficha['archivo']} en datos/pdf.")
            archivo = candidatos[0]
            paginas = cantidad = 0
            for numero, texto in leer_paginas(archivo, ficha["paginas"]):
                if not texto:
                    continue
                partes = divisor.split_text(texto)
                db.executemany("INSERT INTO fragmentos VALUES (?, ?, ?)",
                               [(parte, ficha["id"], numero) for parte in partes])
                paginas += 1
                cantidad += len(partes)
            if not cantidad:
                raise ValueError(f"No se pudo extraer texto de {archivo.name}.")
            db.execute("INSERT INTO fuentes VALUES (?, ?, ?, ?, ?, ?)",
                       (ficha["id"], ficha["corto"], archivo.name, ficha["paginas"], paginas, cantidad))
    return inventario()


def abrir_indice() -> sqlite3.Connection:
    """Abre una conexión de solo lectura por consulta."""
    db = None
    try:
        db = sqlite3.connect(config.INDICE_PDF.as_uri() + "?mode=ro", uri=True)
        db.row_factory = sqlite3.Row
        db.execute("SELECT id FROM fuentes LIMIT 1")
        return db
    except sqlite3.Error as error:
        if db is not None:
            db.close()
        raise VectorStoreVacio("Prepara el índice con python -m src.indice_pdf.") from error


def inventario() -> list[dict]:
    """Resume los PDF procesados sin exponer las rutas del equipo."""
    with closing(abrir_indice()) as db:
        return [dict(fila) for fila in db.execute("SELECT * FROM fuentes ORDER BY id")]


def documento_pdf(fila: sqlite3.Row) -> Document:
    """Conserva la referencia y omite los datos de impresión del pie de la norma."""
    texto = fila["texto"]
    if fila["fuente"] == "NCH" and "Copia para uso exclusivo" in texto:
        texto = texto.partition("Copia para uso exclusivo")[0] + "[Copia de uso exclusivo]"
    return Document(page_content=texto, metadata={
        "id": fila["fuente"], "fuente": fila["archivo"],
        "paginas": str(fila["pagina"]), "seccion": fila["titulo"],
    })


def fragmentos_pdf() -> list[Document]:
    """Lee los fragmentos en el mismo orden en que se extrajeron de cada página."""
    with closing(abrir_indice()) as db:
        filas = db.execute("""
            SELECT texto, fuente, archivo, titulo, pagina FROM fragmentos
            JOIN fuentes ON fuentes.id = fragmentos.fuente ORDER BY fragmentos.rowid
        """)
        return [documento_pdf(fila) for fila in filas]


def buscar_pdf(pregunta: str, k: int) -> list[Document]:
    """Devuelve los documentos a la evaluación y a otros clientes sin métricas."""
    return buscar_pdf_con_origen(pregunta, k)[0]


def buscar_pdf_con_origen(pregunta: str, k: int) -> tuple[list[Document], str | None]:
    """Identifica la fuente solo cuando se encontraron pasajes con el glosario."""
    # Ante un cambio explícito de fuente, la pregunta actual prima sobre los turnos anexos.
    actual, separador, _ = pregunta.partition("\n")
    fuente, frases = terminos_ingles(actual)
    if separador and not frases:
        fuente, frases = terminos_ingles(pregunta)
    if frases:
        documentos = buscar_expresion(expresion_ingles(frases), k, fuente)
        if documentos:
            return documentos, fuente
    return buscar_expresion(expresion_pdf(pregunta), k), None


def expresion_pdf(pregunta: str) -> str:
    """Construye una expresión FTS5 con términos de la pregunta y categorías numeradas."""
    palabras = re.findall(r"[^\W_]+", pregunta.casefold())
    terminos = dict.fromkeys(p for p in palabras if len(p) >= 3 and p not in COMUNES)
    # FTS5 puntúa la frase completa sin buscar números sueltos en todas las páginas.
    for nombre, numero in zip(palabras, palabras[1:]):
        if nombre in {"categoría", "categoria"} and numero.isdecimal():
            terminos[f"{nombre} {numero}"] = None
    return " OR ".join(f'"{p}"' for p in terminos)


def buscar_expresion(expresion: str, k: int, fuente: str | None = None) -> list[Document]:
    """Consulta FTS5 con una expresión construida solo a partir de términos validados."""
    if not expresion:
        return []
    with closing(abrir_indice()) as db:
        filas = db.execute("""
            SELECT texto, fuente, archivo, titulo, pagina FROM fragmentos
            JOIN fuentes ON fuentes.id = fragmentos.fuente
            WHERE texto MATCH ? AND (? IS NULL OR fragmentos.fuente = ?)
            ORDER BY rank, fragmentos.rowid LIMIT ?
        """, (expresion, fuente, fuente, k))
        return [documento_pdf(fila) for fila in filas]


if __name__ == "__main__":
    try:
        for fuente in indexar_pdf():
            print(f"{fuente['id']} | {fuente['con_texto']}/{fuente['paginas']} páginas con texto "
                  f"| {fuente['fragmentos']} fragmentos")
    except (ValueError, pdfium.PdfiumError, sqlite3.Error) as fallo:
        raise SystemExit(str(fallo)) from fallo
