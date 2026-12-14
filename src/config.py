"""Configura las rutas, los modelos y los parámetros de búsqueda del Copiloto HCP."""

import os  # Lee las variables de entorno.
from pathlib import Path  # Construye las rutas del proyecto.

from dotenv import load_dotenv  # Carga las variables definidas en .env.


class ConfiguracionError(RuntimeError):
    """Indica que falta un parámetro obligatorio o que su valor es inválido."""


RAIZ_PROYECTO = Path(__file__).resolve().parents[1]
load_dotenv(RAIZ_PROYECTO / ".env")

# El corpus de desarrollo se mantiene separado de las fichas de Gate 3.
CARPETA_PDF = RAIZ_PROYECTO / "datos/pdf"
INDICE_PDF = RAIZ_PROYECTO / "datos/indice/corpus.sqlite"
BUSQUEDA_PDF = os.getenv("BUSQUEDA_PDF", "sqlite").strip().lower()
if BUSQUEDA_PDF not in {"sqlite", "chroma"}:
    raise ConfiguracionError("BUSQUEDA_PDF debe ser sqlite o chroma.")

CARPETA_CORPUS = RAIZ_PROYECTO / os.getenv("CARPETA_CORPUS", "docs/corpus")
CARPETA_VECTORSTORE = RAIZ_PROYECTO / os.getenv("CARPETA_VECTORSTORE", "chroma_db")
CARPETA_LOGS = RAIZ_PROYECTO / os.getenv("CARPETA_LOGS", "logs")

MODELO_CHAT = os.getenv("MODELO_CHAT", "gemini-3.5-flash-lite")
MODELO_EMBEDDINGS = os.getenv("MODELO_EMBEDDINGS", "models/gemini-embedding-001")

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "600"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "80"))
K_POR_DEFECTO = int(os.getenv("K_POR_DEFECTO", "4"))
TIPO_BUSQUEDA = os.getenv("TIPO_BUSQUEDA", "similarity")

if not 0 <= CHUNK_OVERLAP < CHUNK_SIZE:
    raise ConfiguracionError("CHUNK_OVERLAP debe ser no negativo y menor que CHUNK_SIZE.")
if not 1 <= K_POR_DEFECTO <= 8:
    raise ConfiguracionError("K_POR_DEFECTO debe estar entre 1 y 8.")


def verificar_api_key() -> str:
    """Devuelve la clave de Gemini o lanza ConfiguracionError si falta."""
    clave = os.getenv("GEMINI_API_KEY", "").strip() or os.getenv("GOOGLE_API_KEY", "").strip()
    if not clave:
        raise ConfiguracionError("Configura GEMINI_API_KEY en el archivo .env local.")
    return clave
