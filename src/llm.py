"""Crea y reutiliza los clientes de Gemini para chat y embeddings."""

from functools import lru_cache  # Reutiliza cada cliente después de crearlo.

from langchain_google_genai import (
    ChatGoogleGenerativeAI,  # Genera respuestas a partir de mensajes.
    GoogleGenerativeAIEmbeddings,  # Convierte textos en vectores para la búsqueda.
)

from src import config  # Define los modelos y valida la clave de acceso.


@lru_cache(maxsize=1)
def obtener_modelo_chat() -> ChatGoogleGenerativeAI:
    """Devuelve el cliente que genera las respuestas del Copiloto."""
    return ChatGoogleGenerativeAI(
        model=config.MODELO_CHAT, google_api_key=config.verificar_api_key()
    )


@lru_cache(maxsize=1)
def obtener_embeddings() -> GoogleGenerativeAIEmbeddings:
    """Devuelve el cliente que vectoriza los documentos y las consultas."""
    return GoogleGenerativeAIEmbeddings(
        model=config.MODELO_EMBEDDINGS, google_api_key=config.verificar_api_key()
    )
