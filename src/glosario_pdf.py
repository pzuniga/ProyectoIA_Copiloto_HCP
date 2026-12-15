"""Equivalencias de búsqueda para las dos fuentes en inglés del catálogo de PDF."""

import re  # Reconoce nombres y términos completos, sin interpolar texto libre en FTS5.
import unicodedata  # Admite consultas con o sin tildes.


# Las expresiones describen conceptos, sin páginas, números de fragmento ni respuestas del banco.
_TERMINOS = {
    r"indicador(?:es)? (?:de |de la )?calidad (?:de |de los )?datos|data quality indicators?": "data quality indicators",
    r"datos? primarios?|primary data": "primary data",
    r"datos? secundarios?|secondary data": "secondary data",
    r"datos? de actividad|activity data": "activity data",
    r"factor de emision|emission factor": "emission factor",
    r"factores de emision|emission factors": "emission factors",
    r"cuna a (?:la )?puerta|cradle to gate": "cradle to gate",
    r"transporte (?:aguas arriba|previo)|upstream transportation": "upstream transportation",
    r"fin (?:de |de la )?vida(?: util)?|end of life": "end of life",
    r"uso (?:del |de )?producto|product use": "product use",
    r"unidad declarada|declared unit": "declared unit",
    r"unidad funcional|functional unit": "functional unit",
    r"envases?|embalajes?|empaques?|packaging": "packaging",
    r"huella de carbono (?:del |de )?producto|product carbon footprint": "product carbon footprint",
    r"limites? del sistema|system boundary": "system boundary",
}
_CANTIDADES = {
    "dos": "two", "tres": "three", "cuatro": "four", "cinco": "five", "seis": "six",
    "2": "two", "3": "three", "4": "four", "5": "five", "6": "six",
}


def terminos_ingles(pregunta: str) -> tuple[str, list[str]]:
    """Acota la expansión a una fuente explícita y un tema reconocido en la pregunta."""
    texto = unicodedata.normalize("NFD", pregunta.casefold())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = " ".join(re.findall(r"[a-z0-9]+", texto))
    ghg = bool(re.search(r"\b(?:ghg protocol|protocolo ghg|ghg product standard)\b", texto))
    pact = bool(re.search(r"\bpact\b", texto))
    otras = r"\b(?:iso 14067|huellachile|huella chile|nch|guia (?:de |del )?(?:construccion|mineria|proveedores))\b"
    if ghg == pact or re.search(otras, texto):
        return "", []
    frases = []
    for patron, termino in _TERMINOS.items():
        if hallazgo := re.search(rf"\b(?:{patron})\b", texto):
            anteriores = texto[:hallazgo.start()].split()
            if anteriores:
                numero = _CANTIDADES.get(anteriores[-1], anteriores[-1])
                if numero in _CANTIDADES.values():
                    frases.append(f"{numero} {termino}")
            frases.append(termino)
    if not frases:
        return "", []
    # Los términos secundarios acompañan al concepto y no activan el glosario por sí solos.
    if re.search(r"\b(?:recopilar|recoger|recolectar|collect)\b", texto) and "primary data" in frases:
        frases.append("collect primary data")
    if re.search(r"\b(?:peso|weight)\b", texto) and "packaging" in frases:
        frases.append("weight")
    return ("GHG" if ghg else "PACT"), frases


def expresion_ingles(frases: list[str]) -> str:
    """Favorece definiciones y enumeraciones cuando se pide una lista de indicadores."""
    expresion = " OR ".join(f'"{frase}"' for frase in frases)
    if "data quality indicators" in frases:
        definiciones = '"defines" OR "defined" OR "definition" OR "list" OR "listed"'
        expresion += f' OR ("data quality indicators" AND ({definiciones}))'
    return expresion
