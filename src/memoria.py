"""Acota el historial que acompaña una petición sin mantener sesiones en el servidor."""

import re  # Retira la numeración que solo tenía sentido en una consulta anterior.
from html import escape  # Delimita los datos no confiables en el prompt.
from typing import Annotated  # Comparte los límites entre FastAPI y la consola.

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter  # Valida también llamadas directas.

from src.prevencion_prompt_inyection import validar_pregunta  # Aplica el mismo filtro a ambos textos.

MAX_TURNOS = 5
MAX_RESPUESTA = 1200


class Turno(BaseModel):
    """Un intercambio previo, sin fuentes, métricas ni instrucciones de sistema."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid", frozen=True)
    pregunta: str = Field(min_length=3, max_length=1000)
    respuesta: str = Field(min_length=1, max_length=MAX_RESPUESTA)


Historial = Annotated[list[Turno], Field(max_length=MAX_TURNOS)]
_ADAPTADOR = TypeAdapter(Historial)


def validar_historial(historial: list | None) -> list[Turno]:
    """Rechaza datos mal formados o sospechosos antes de buscar o llamar al modelo."""
    turnos = _ADAPTADOR.validate_python([] if historial is None else historial)
    for turno in turnos:
        validar_pregunta(turno.pregunta)
        validar_pregunta(turno.respuesta)
    return turnos


def sin_numeracion(texto: str) -> str:
    """Tolera preguntas copiadas de listas, incluidas las numeradas en negrita."""
    return re.sub(r"^(?:\d{1,3}[.)]\s+|[-•]\s+)", "", texto.strip(" \t\n\r*")).strip(" *")


# Solo las declaraciones explícitas del usuario pueden definir el producto.
_DECLARACION = re.compile(
    r"(?:(?:corrijo|corrección|ahora|en realidad)[:,]?\s+)*"
    r"(?:(?:(?:estoy|estamos)\s+(?:desarrollando|haciendo|calculando|evaluando|analizando|estudiando)|"
    r"(?:voy a|vamos a)\s+(?:desarrollar|hacer|calcular|evaluar|analizar|estudiar)|"
    r"evalúo|evaluamos|analizo|estudio|calculo|trabajo en)\s+"
    r"(?:(?:la |una |mi )?(?:hcp|huella de carbono(?: de producto)?) (?:de |del |para ))?"
    r"|(?:mi |el )?(?:producto|servicio)(?: (?:que (?:estoy evaluando|evalúo)|evaluado|en estudio))?"
    r"(?: es |:\s*)|(?:mi |la )?hcp (?:es )?(?:para |de )|(?:fabrico|fabricamos|produzco|producimos) )"
    r"(?P<caso>[\wáéíóúüñ%° /()+-]{2,150})[.!]?", re.IGNORECASE,
)
_RECUERDO = re.compile(
    r"(?:recuerdas |me recuerdas )?(?:qu[ée] (?:producto|servicio) (?:estoy evaluando|estamos evaluando|"
    r"evalúo|evaluamos|estoy analizando|estamos analizando|estoy estudiando|mencioné|te indiqué|te dije|"
    r"estoy considerando)|cu[aá]l es (?:mi|nuestro|el) (?:producto|servicio)(?: en estudio| evaluado)?|"
    r"de qu[ée] (?:producto|servicio) (?:hablamos|estamos hablando)|qu[ée] estoy evaluando)", re.IGNORECASE,
)


def extraer_caso(texto: str) -> str:
    """Conserva la descripción literal del usuario, incluido el punto de entrega."""
    coincidencia = _DECLARACION.fullmatch(sin_numeracion(texto))
    if not coincidencia:
        return ""
    caso = " ".join(coincidencia["caso"].split())
    if caso.casefold() in {"un producto", "una hcp", "mi hcp", "la hcp", "hcp", "un servicio"}:
        return ""
    # Estar evaluando un aspecto metodológico no identifica el producto.
    if re.match(r"(?:(?:el|la|los|las|un|una|mi) )?(?:unidad (?:declarada|funcional)|l[ií]mites?|"
                r"datos de actividad|impactos?|requisitos?|emisiones?|metodolog[ií]a|huella de carbono|hcp)\b",
                caso, re.I):
        return ""
    if re.search(r"\b(?:qué|cuál|cómo|debo|necesito|debería|y quiero|exige|requiere|equivale|"
                 r"corresponde|norma|obligatorio|según|cumple|cuánto|dime|explica|demuestra|"
                 r"incluye|excluye|certificado|certificada|deberían|recomienda|debe|deben|son|es)\b", caso, re.I):
        return ""
    return caso if any(c.isalpha() for c in caso) else ""


def caso_declarado(turnos: list[Turno], antecedente: str = "") -> str:
    """Lee solo intervenciones del usuario. La declaración más reciente reemplaza a la anterior."""
    if caso := extraer_caso(antecedente):
        return caso
    for turno in reversed(turnos):
        if caso := extraer_caso(turno.pregunta):
            return caso
    return ""


def respuesta_de_memoria(pregunta: str, caso: str) -> tuple[str, str] | None:
    """Resuelve solo presentación y recuerdo del caso. Una pregunta técnica sigue la cadena RAG."""
    if actual := extraer_caso(pregunta):
        return "caso_declarado", (
            f"Tomaré como referencia {actual}. "
            "¿Quieres empezar por la unidad declarada, los límites del sistema o los datos de actividad?"
        )
    texto = sin_numeracion(pregunta).strip("¿?!. ")
    if _RECUERDO.fullmatch(texto):
        if caso:
            return "caso_recordado", f"Según lo que indicaste, estás evaluando {caso}."
        return "caso_pendiente", (
            "No encuentro una declaración del producto en los últimos cinco intercambios. "
            "¿Qué producto o servicio estás evaluando? Puedes escribir «Mi producto es…»."
        )
    return None


def consulta_con_contexto(pregunta: str, antecedente: str, turnos: list[Turno]) -> str:
    """Mantiene la pregunta actual completa y acota el aporte de las preguntas previas."""
    pregunta = sin_numeracion(pregunta)
    consulta = f"{antecedente} {pregunta}".strip()
    if caso := caso_para_consulta(pregunta, turnos, antecedente):
        return f"{pregunta}\nProducto o servicio del estudio: {caso}"
    if not turnos or not es_seguimiento(pregunta):
        return consulta
    # El último planteamiento autónomo delimita el caso. Nunca buscar respuestas generadas.
    previas = []
    for turno in reversed(turnos):
        previas.append(sin_numeracion(turno.pregunta)[:160])
        if not es_seguimiento(turno.pregunta):
            break
    return "\n".join([consulta, *previas])


def es_seguimiento(pregunta: str) -> bool:
    """Heurística local para preguntas breves y alusiones al caso en curso."""
    palabras = re.findall(r"\w+", sin_numeracion(pregunta).casefold())
    if not palabras:
        return False
    if palabras[0] in {"ahora", "cambiando", "otro", "otra"}:
        return False
    referencias = {"este", "esta", "ese", "esa", "esto", "eso", "anterior", "mismo", "misma", "su", "sus"}
    acciones = {"debo", "debería", "puedo", "necesito", "tengo", "considerar", "incluir"}
    return (
        len(palabras) <= 5
        or palabras[0] == "y"
        or not referencias.isdisjoint(palabras)
        or (len(palabras) <= 10 and not acciones.isdisjoint(palabras))
    )


def caso_para_consulta(pregunta: str, turnos: list[Turno], antecedente: str = "") -> str:
    """Limita el contexto a seguimientos. Una consulta autónoma conserva su tema."""
    if not es_seguimiento(pregunta):
        return ""
    if antecedente:
        return extraer_caso(antecedente)
    for turno in reversed(turnos):
        if caso := extraer_caso(turno.pregunta):
            return caso
        if not es_seguimiento(turno.pregunta):
            break
    return ""


def formatear_historial(turnos: list[Turno]) -> str:
    """Serializa del turno más antiguo al más reciente, fuera del contexto citable."""
    def limpiar(texto: str) -> str:
        return escape(re.sub(r"\[\s*\d+(?:\s*[,–-]\s*\d+)*\s*\]", "", texto))

    return "\n".join(
        f"<turno><consulta>{limpiar(t.pregunta)}</consulta>"
        f"<respuesta>{limpiar(t.respuesta)}</respuesta></turno>"
        for t in turnos
    )
