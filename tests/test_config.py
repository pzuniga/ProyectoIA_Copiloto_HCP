"""Pruebas locales de la etapa 1. No requieren API ni conexión a internet."""

from pathlib import Path  # Permite comparar la ruta del proyecto con la esperada.

import pytest  # Ejecuta casos de prueba y comprueba las excepciones esperadas.

from src import config  # Contiene los parámetros y la excepción de configuración.
from src.llm import (
    obtener_embeddings,  # Obtiene el cliente de vectores.
    obtener_modelo_chat,  # Obtiene el cliente de chat.
)


def test_configuracion_rag():
    """Verifica la raíz del proyecto, el solapamiento y el número de fragmentos."""
    assert config.RAIZ_PROYECTO == Path(__file__).resolve().parents[1]
    assert 0 <= config.CHUNK_OVERLAP < config.CHUNK_SIZE
    assert 1 <= config.K_POR_DEFECTO <= 8


@pytest.mark.parametrize("cliente", [obtener_modelo_chat, obtener_embeddings])
def test_falta_credencial(monkeypatch, cliente):
    """Comprueba que cada cliente detecte la ausencia de credenciales."""
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    cliente.cache_clear()  # Evita reutilizar un cliente creado en otra prueba.
    with pytest.raises(config.ConfiguracionError, match="GEMINI_API_KEY"):
        cliente()
