"""Prepara la evidencia documental y comprueba las referencias de la respuesta."""

import re  # Reconoce las referencias numeradas del texto.
from html import escape  # Evita que los datos cierren los delimitadores del contexto.


def formatear_contexto(documentos: list) -> tuple[str, list[dict]]:
    """Numera los fragmentos y conserva el texto, la fuente y las páginas para su revisión."""
    bloques, citas = [], []
    for numero, doc in enumerate(documentos, 1):
        meta = doc.metadata
        texto = doc.page_content.strip()
        fuente = meta["fuente"]
        if fuente.lower().endswith(".pdf"):
            fuente = f"{meta['seccion']} | {fuente} | pág. {meta['paginas']}"
        bloques.append(f"[{numero}] {escape(fuente)}\n{escape(texto)}")
        citas.append({
            "numero": numero, "fuente": meta["fuente"], "paginas": meta.get("paginas", ""),
            "seccion": meta.get("seccion", ""), "fragmento": texto,
        })
    return "\n\n".join(bloques), citas


def extraer_texto(contenido: str | list) -> str:
    """Extrae el texto visible de Gemini cuando llega como cadena o como bloques."""
    if isinstance(contenido, str):
        return contenido.strip()
    partes = []
    for bloque in contenido or []:
        if isinstance(bloque, str):
            partes.append(bloque)
        elif isinstance(bloque, dict) and bloque.get("type") == "text":
            partes.append(bloque.get("text", ""))
    return "\n".join(partes).strip()


def citas_utilizadas(texto: str, citas: list[dict]) -> list[dict]:
    """Devuelve solo las citas usadas y rechaza una numeración ajena al contexto."""
    indices = re.findall(r"\[([^\]]*)\]", texto)
    disponibles = {str(cita["numero"]): cita for cita in citas}
    if any(i not in disponibles for i in indices):
        return []
    return [disponibles[i] for i in dict.fromkeys(indices)]
