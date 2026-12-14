# Compila React sin instalar Node en la imagen de FastAPI.
FROM node:24-bookworm-slim AS interfaz
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/index.html frontend/vite.config.js ./
COPY frontend/src/ ./src/
COPY frontend/public/ ./public/
RUN npm run build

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
COPY docs/catalogo_corpus.json docs/banco_hcp_v1.json ./docs/
COPY --from=interfaz /frontend/dist/ ./api/web/

EXPOSE 8000

# Indexa los PDF montados en modo de solo lectura antes de abrir la API.
CMD ["sh", "-c", "python -m src.indice_pdf && exec python -m uvicorn api.main:app --host 0.0.0.0 --port 8000"]
