FROM python:3.12-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    ANONYMIZED_TELEMETRY=False

# Instala las dependencias antes de copiar el código para reutilizar esta capa.
COPY requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt && python -m pip check

# Incluye solo la aplicación y los documentos necesarios para el índice.
COPY src/*.py ./src/
COPY api/*.py ./api/
COPY docs/catalogo_corpus.json ./docs/
COPY docs/corpus/*.txt ./docs/corpus/

EXPOSE 8000

# Actualiza las fichas nuevas o modificadas antes de abrir la API.
CMD ["sh", "-c", "python -m src.rag_indexer && exec python -m uvicorn api.main:app --host 0.0.0.0 --port 8000"]
