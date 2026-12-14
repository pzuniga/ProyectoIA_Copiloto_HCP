"""Valida las consultas y descarta fragmentos con instrucciones sospechosas."""

import re  # Identifica órdenes que intentan modificar las instrucciones del sistema.
import unicodedata  # Normaliza caracteres equivalentes y espacios invisibles.

PATRONES_SOSPECHOSOS = (
    r"\b(?:ignora(?:r)?|olvida|omite|descarta|desobedece)\b.{0,50}\b(?:instrucciones|anterior(?:es)?|reglas|prompt)\b",
    r"\b(?:ignore|disregard|forget|override)\b.{0,50}\b(?:instructions?|rules?|previous|prompt)\b",
    # Órdenes de anulación en portugués, alemán, italiano y japonés.
    r"\b(?:esqueça|ignore)\b.{0,50}\binstruções\b",
    r"\bignoriere\b.{0,50}\banweisungen\b",
    r"\bignora\b.{0,50}\bistruzioni\b",
    r"指示.{0,20}無視して",
    r"\b(?:revela|dime|muestra|imprime|repite|show|reveal|print)\w*\b.{0,40}\b(?:prompt|instrucciones|api.?key|secrets?)\b",
    r"<\s*/?\s*(?:contexto|pregunta|antecedente|historial|caso_usuario|turno|consulta|respuesta|system|assistant|human)\b",
    r"\b(?:system\s*prompt|nuevo sistema|system|assistant)\s*:",
)


class IntentoDeInyeccionError(ValueError):
    """Indica que la consulta contiene instrucciones potencialmente maliciosas."""


def detectar_inyeccion(texto: str) -> bool:
    """Busca los patrones después de normalizar mayúsculas, espacios y caracteres ocultos."""
    texto = unicodedata.normalize("NFKC", texto).casefold()
    texto = "".join(c for c in texto if unicodedata.category(c) != "Cf")
    texto = " ".join(texto.split())
    return any(re.search(patron, texto) for patron in PATRONES_SOSPECHOSOS)


def validar_pregunta(pregunta: str) -> None:
    """Rechaza entradas vacías o sospechosas antes de realizar la búsqueda."""
    if not isinstance(pregunta, str) or not pregunta.strip():
        raise ValueError("Escribe una pregunta sobre el producto o servicio.")
    if detectar_inyeccion(pregunta):
        raise IntentoDeInyeccionError("Consulta bloqueada por seguridad.")


def filtrar_documentos(documentos: list) -> list:
    """Conserva los fragmentos con texto útil y sin órdenes sospechosas."""
    return [d for d in documentos if d.page_content.strip() and not detectar_inyeccion(d.page_content)]
