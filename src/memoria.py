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


def consulta_con_contexto(pregunta: str, antecedente: str, turnos: list[Turno]) -> str:
    """Mantiene la pregunta actual completa y acota el aporte de las preguntas previas."""
    consulta = f"{antecedente} {pregunta}".strip()
    if not turnos or not es_seguimiento(pregunta):
        return consulta
    # El último planteamiento autónomo delimita el caso. Nunca buscar respuestas generadas.
    previas = []
    for turno in reversed(turnos):
        previas.append(turno.pregunta[:160])
        if not es_seguimiento(turno.pregunta):
            break
    return "\n".join([consulta, *previas])


def es_seguimiento(pregunta: str) -> bool:
    """Heurística local para preguntas breves y alusiones al caso en curso."""
    palabras = re.findall(r"\w+", pregunta.casefold())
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


def formatear_historial(turnos: list[Turno]) -> str:
    """Serializa del turno más antiguo al más reciente, fuera del contexto citable."""
    def limpiar(texto: str) -> str:
        return escape(re.sub(r"\[\s*\d+(?:\s*[,–-]\s*\d+)*\s*\]", "", texto))

    return "\n".join(
        f"<turno><consulta>{limpiar(t.pregunta)}</consulta>"
        f"<respuesta>{limpiar(t.respuesta)}</respuesta></turno>"
        for t in turnos
    )
