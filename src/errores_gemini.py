"""Mensajes compartidos por la consola y FastAPI para consultas a Gemini."""

from google.genai.errors import APIError  # Incluye los errores HTTP del servidor.
from langchain_google_genai._common import GoogleGenerativeAIError  # Errores de LangChain.
from langchain_google_genai.chat_models import GoogleConnectionError, GoogleTimeoutError  # Red y espera.

ERRORES_GEMINI = (APIError, GoogleGenerativeAIError, ConnectionError, TimeoutError)


def codigo_proveedor(error: Exception) -> int | None:
    """Lee el código HTTP directo o el de la causa que conserva LangChain."""
    if isinstance(error, ERRORES_GEMINI):
        for fallo in (error, error.__cause__):
            codigo = getattr(fallo, "code", None)
            if isinstance(codigo, int) and 400 <= codigo <= 599:
                return codigo
    return None


def mensaje_gemini(error: Exception) -> str:
    """Explica el fallo sin mostrar el texto de la excepción ni la solicitud."""
    codigo = codigo_proveedor(error)
    if codigo is not None:
        motivos = {
            400: "Gemini rechazó la solicitud. Revisa los parámetros del modelo.",
            401: "Revisa la clave de Gemini.",
            403: "Revisa los permisos del proyecto de Gemini.",
            404: "Revisa el nombre y la disponibilidad del modelo de Gemini.",
            429: "Se alcanzó un límite de uso de Gemini. Revisa la cuota del proyecto.",
            503: "Gemini no está disponible temporalmente. Intenta más tarde o usa Buscar en PDF.",
            504: "Se agotó el tiempo de espera del proveedor.",
        }
        motivo = motivos.get(codigo, "Gemini no pudo completar la solicitud.")
        return f"HTTP {codigo} de Gemini. {motivo}"
    if isinstance(error, (TimeoutError, GoogleTimeoutError)):
        return "Se agotó el tiempo de espera de la consulta a Gemini."
    if isinstance(error, (ConnectionError, GoogleConnectionError)):
        return "No se pudo establecer la conexión con Gemini."
    return "No se pudo completar la consulta a Gemini."
