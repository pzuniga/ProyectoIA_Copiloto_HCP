"""Registra latencia, tokens y costo estimado del modelo de chat por consulta."""

import json  # Serializa cada registro en una línea.
import re  # Oculta correos y credenciales frecuentes.
from contextlib import contextmanager  # Delimita cada etapa medida.
from datetime import date, datetime, timezone  # Fecha UTC y vigencia de las tarifas.
from time import perf_counter  # Mide intervalos sin depender del reloj del sistema.

from src import config  # Indica el modelo y la carpeta de registros.


@contextmanager
def medir(tiempos: dict, etapa: str):
    """Mide la duración en milisegundos incluso si la etapa falla."""
    inicio = perf_counter()
    try:
        yield
    finally:
        tiempos[etapa] = round((perf_counter() - inicio) * 1000, 3)


def calcular_costo(entrada: int, salida: int, fecha: date) -> float | None:
    """Estima el costo estándar de texto en USD por modelo."""
    modelo = config.MODELO_CHAT.removeprefix("models/")
    if modelo == "gemini-3.5-flash-lite":
        precio_entrada, precio_salida = 0.30, 2.50
    elif modelo == "gemini-3.6-flash":
        precio_entrada, precio_salida = (0.75, 3.75) if fecha.year <= 2026 else (1.50, 7.50)
    else:
        return None
    # Tarifas por millón de tokens de texto, incluida la salida de razonamiento.
    return round((entrada * precio_entrada + salida * precio_salida) / 1_000_000, 8)


def resumir_uso(uso: dict | None) -> tuple[dict | None, float | None]:
    """Distingue un consumo desconocido de una consulta sin generación."""
    if not uso or uso.get("input_tokens") is None or uso.get("output_tokens") is None:
        return None, None
    entrada, salida = uso["input_tokens"], uso["output_tokens"]
    tokens = {"entrada": entrada, "salida": salida, "total": entrada + salida}
    return tokens, calcular_costo(entrada, salida, datetime.now(timezone.utc).date())


def guardar_jsonl(pregunta: str, estado: str, metricas: dict) -> None:
    """Guarda la pregunta con enmascaramiento básico y omite documentos y respuestas."""
    texto = re.sub(r"\S+@\S+|AIza[\w-]+|sk-[\w-]+", "[omitido]", pregunta)
    texto = re.sub(r"(?i)\b(?:\w*api[_ -]?key|token|clave|contraseña|bearer)\b\s*[:=]?\s*\S+",
                   "[omitido]", texto)
    registro = {
        "fecha": datetime.now(timezone.utc).isoformat(), "pregunta": texto,
        "estado": estado, "modelo": config.MODELO_CHAT, **metricas,
    }
    config.CARPETA_LOGS.mkdir(parents=True, exist_ok=True)
    with (config.CARPETA_LOGS / "registro_rag.jsonl").open("a", encoding="utf-8") as archivo:
        archivo.write(json.dumps(registro, ensure_ascii=False) + "\n")
