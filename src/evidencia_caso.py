"""Busca pasajes del material estudiado que respondan a la pregunta técnica actual."""

import re  # Solo admite palabras al construir las frases para SQLite.

from langchain_core.documents import Document  # Mantiene las referencias originales de cada fragmento.

from src.indice_pdf import COMUNES, buscar_expresion  # Consulta el índice local sin pedir embeddings.
from src.prevencion_prompt_inyection import filtrar_documentos  # No desplaza evidencia con texto sospechoso.


def expresion_caso(caso: str, pregunta: str) -> tuple[str, int]:
    """Exige coincidencia del producto y del tema sin fijar una guía o una página."""
    producto = re.split(r"\b(?:a la salida|en la puerta|puesto en|a granel|de la cuna)\b", caso.casefold())[0]
    ignorar = COMUNES | {"tonelada", "toneladas", "kilogramo", "kilogramos", "unidad", "producto", "servicio"}
    palabras = [p for p in re.findall(r"[^\W\d_]+", producto) if len(p) >= 3 and p not in ignorar]
    if not palabras:
        return "", 0
    familia = palabras[0]
    ficha = f"ficha de {familia}"
    if re.search(r"\bunidad(?:es)?\b", pregunta, re.I):
        nombre = " ".join(palabras[:4])
        return f'"{nombre}" AND ("unidad declarada" OR "unidad funcional")', 1
    if re.search(r"\b(?:l[ií]mites?|frontera|alcance|etapas?|m[oó]dulos?)\b", pregunta, re.I):
        cantidad = 1
        temas = [ficha, "módulos del ciclo de vida", "cuna a la puerta", "límites del sistema"]
    elif re.search(r"\b(?:datos?|insumos?|recopilar|inventario|consumos?)\b", pregunta, re.I):
        # El inventario puede continuar en un segundo fragmento de la tabla.
        cantidad = 2
        temas = [ficha, "datos de actividad", "insumos y energía", "fuente habitual", "dato de actividad"]
    else:
        return "", 0
    return f'"{familia}" AND (' + " OR ".join(f'"{tema}"' for tema in temas) + ")", cantidad


def complementar_evidencia(documentos: list[Document], caso: str, pregunta: str, k: int) -> list[Document]:
    """Reserva hasta dos plazas para pasajes específicos y conserva el resto de la búsqueda."""
    expresion, cantidad = expresion_caso(caso, pregunta)
    if not expresion:
        return documentos
    if k < 3:
        cantidad = 1
    exactos = filtrar_documentos(buscar_expresion(expresion, cantidad))
    if not exactos:
        return documentos
    unicos = {}
    for doc in [*exactos, *documentos]:
        clave = (doc.metadata["fuente"], doc.metadata.get("paginas"), doc.page_content)
        unicos.setdefault(clave, doc)
    return list(unicos.values())[:k]
