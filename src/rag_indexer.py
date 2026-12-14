"""Carga el corpus HCP, actualiza el índice de Chroma y permite consultar fragmentos."""

import argparse  # Lee las opciones de la consola.
import hashlib  # Genera identificadores reproducibles.
import json  # Lee el catálogo de fichas y sus referencias.
import math  # Normaliza los vectores de prueba.
import re  # Separa las palabras para la prueba local.
from pathlib import Path  # Localiza los archivos y la base vectorial.

from langchain_chroma import Chroma  # Almacena y recupera los fragmentos.
from langchain_core.documents import Document  # Reúne texto y metadatos de cada ficha.
from langchain_core.embeddings import Embeddings  # Define la interfaz de los vectores de prueba.
from langchain_google_genai._common import GoogleGenerativeAIError  # Identifica fallos de Gemini.
from langchain_text_splitters import RecursiveCharacterTextSplitter  # Divide textos largos.

from src import config  # Centraliza las rutas y los parámetros del RAG.
from src.llm import obtener_embeddings  # Obtiene el cliente de embeddings de Gemini.


class VectorStoreVacio(Exception):
    """Indica que aún no se ha indexado el corpus seleccionado."""


class EmbeddingsPrueba(Embeddings):
    """Compara palabras compartidas sin usar la API. Solo se usa con --local."""

    def embed_query(self, text: str) -> list[float]:
        """Cuenta palabras en posiciones estables y normaliza el vector."""
        vector = [0.0] * 2048
        for palabra in re.findall(r"\b\w{4,}\b", text.lower()):
            if palabra in {"para", "como", "cómo", "esta", "este", "cuál"}:
                continue
            posicion = int(hashlib.sha256(palabra.encode()).hexdigest(), 16) % len(vector)
            vector[posicion] += 1
        norma = math.sqrt(sum(valor ** 2 for valor in vector)) or 1
        return [valor / norma for valor in vector]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Aplica la misma transformación a los textos del corpus."""
        return [self.embed_query(texto) for texto in texts]


def cargar_documentos(carpeta: Path = config.CARPETA_CORPUS) -> list[Document]:
    """Comprueba el catálogo y carga cada TXT con su fuente y referencia."""
    carpeta = Path(carpeta)
    catalogo = json.loads((carpeta.parent / "catalogo_corpus.json").read_text(encoding="utf-8"))
    fichas = {f["archivo"]: f for f in catalogo["fichas"]}
    archivos = {ruta.name for ruta in carpeta.glob("*.txt")}
    if not fichas or len(fichas) != len(catalogo["fichas"]) or archivos != set(fichas):
        raise ValueError("Revisa el catálogo y los TXT. Hay fichas ausentes, repetidas o sin registrar.")

    documentos = []
    textos = set()
    for nombre in sorted(archivos):
        texto = (carpeta / nombre).read_text(encoding="utf-8-sig").strip()
        if not texto or texto in textos:
            raise ValueError(f"Ficha vacía o duplicada: {nombre}")
        textos.add(texto)
        datos = {**fichas[nombre], "fuente": nombre, "version": catalogo["version"]}
        documentos.append(Document(page_content=texto, metadata=datos))
    return documentos


def generar_id(fragmento: Document) -> str:
    """Identifica cada fragmento por su contenido y su referencia documental."""
    datos = json.dumps(fragmento.metadata, sort_keys=True)
    return hashlib.sha256(f"{datos}|{fragmento.page_content}".encode()).hexdigest()


def abrir_indice(carpeta: Path, local: bool) -> Chroma:
    """Mantiene los vectores de prueba separados de los de Gemini."""
    return Chroma(
        collection_name="hcp_v2_local" if local else "hcp_v2_gemini",
        persist_directory=str(Path(carpeta) / "prueba_local" if local else carpeta),
        embedding_function=EmbeddingsPrueba() if local else obtener_embeddings(),
    )


def indexar_corpus(
    carpeta=config.CARPETA_CORPUS, persist_directory=config.CARPETA_VECTORSTORE, local=False
) -> Chroma:
    """Sincroniza la colección HCP con el catálogo completo sin recalcular lo que ya existe."""
    documentos = cargar_documentos(carpeta)
    divisor = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE, chunk_overlap=config.CHUNK_OVERLAP
    )
    fragmentos = divisor.split_documents(documentos)
    if {f.metadata["fuente"] for f in fragmentos} != {d.metadata["fuente"] for d in documentos}:
        raise ValueError("La división dejó fichas sin fragmentos.")

    actuales = {generar_id(f): f for f in fragmentos}
    indice = abrir_indice(persist_directory, local)
    guardados = set(indice.get(include=[])["ids"])
    nuevos = [clave for clave in actuales if clave not in guardados]
    obsoletos = guardados.difference(actuales)

    # Solo se retiran versiones anteriores después de guardar las nuevas.
    if nuevos:
        indice.add_documents([actuales[clave] for clave in nuevos], ids=nuevos)
    if obsoletos:
        indice.delete(ids=list(obsoletos))

    print(f"Fichas: {len(documentos)} | Fragmentos: {len(actuales)}")
    print(f"Nuevos: {len(nuevos)} | Sin cambios: {len(actuales) - len(nuevos)} | Retirados: {len(obsoletos)}")
    return indice


def cargar_vectorstore(persist_directory=config.CARPETA_VECTORSTORE, local=False) -> Chroma:
    """Abre el índice persistente para consultas posteriores."""
    indice = abrir_indice(persist_directory, local)
    if not indice.get(limit=1, include=[])["ids"]:
        opcion = " --local" if local else ""
        raise VectorStoreVacio(f"Índice vacío. Ejecuta python -m src.rag_indexer{opcion}")
    return indice


def inspeccionar_chunks(indice: Chroma) -> None:
    """Muestra las fuentes y el inicio de cada fragmento almacenado."""
    datos = indice.get()
    print(f"Fragmentos almacenados: {len(datos['ids'])}")
    for meta, texto in zip(datos["metadatas"], datos["documents"]):
        print(f"{meta['fuente']} | {texto.splitlines()[0]}")


def buscar_similares(indice: Chroma, pregunta: str, k=config.K_POR_DEFECTO) -> list[Document]:
    """Busca referencias técnicas sin mezclar los ejercicios ficticios."""
    if not pregunta.strip():
        raise ValueError("Escribe una consulta para buscar fragmentos.")
    buscador = indice.as_retriever(
        search_type=config.TIPO_BUSQUEDA, search_kwargs={"k": k, "filter": {"id": {"$ne": "SIM"}}}
    )
    return buscador.invoke(pregunta.strip())


def main() -> None:
    """Ejecuta la indexación, la inspección o una búsqueda desde la consola."""
    parser = argparse.ArgumentParser(description="Índice de fichas HuellaChile v2")
    parser.add_argument("--local", action="store_true", help="Prueba léxica sin conexión a Gemini")
    opciones = parser.add_mutually_exclusive_group()
    opciones.add_argument("--inspeccionar", action="store_true", help="Lista los fragmentos guardados")
    opciones.add_argument("--buscar", metavar="PREGUNTA", help="Muestra los fragmentos recuperados")
    args = parser.parse_args()
    print("Modo local de prueba (coincidencia de palabras)" if args.local else "Modo Gemini")
    try:
        if args.inspeccionar:
            inspeccionar_chunks(cargar_vectorstore(local=args.local))
        elif args.buscar is not None:
            resultados = buscar_similares(cargar_vectorstore(local=args.local), args.buscar)
            for i, doc in enumerate(resultados, 1):
                print(f"\n[{i}] {doc.metadata['fuente']} | PDF {doc.metadata['paginas']}")
                print(doc.page_content)
        else:
            indexar_corpus(local=args.local)
    except GoogleGenerativeAIError:
        parser.exit(1, "No se pudieron generar los vectores de Gemini. Revisa conexión, modelo y cuota.\n")
    except (OSError, ValueError, VectorStoreVacio, config.ConfiguracionError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
