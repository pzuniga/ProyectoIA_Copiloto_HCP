# Revisión de requisitos obligatorios de Gate 3

14 de diciembre de 2026 · develop · Aplicación evaluada desde `4e16286`, incluido el cambio `102eb1b` para categorías numeradas. Se aplican los 13 criterios de la [matriz de entrega](entrega_gate3.md). Los resultados de la [entrega original (6942299)](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/tree/6942299c9ad1f70c51c49c5b7c080f62598ebd9e) se presentan por separado.

**13 requisitos con evidencia en la revisión interna.** El [acta de comprobación](verificacion_final_gate3.md) registra los límites de cada ensayo. El [video v3](demo_gate3_mejorado_v3.mp4) presenta las evidencias en orden de demostración. La [matriz audiovisual](matriz_evidencias_video.md) recoge el instante de cada indicador.

| ID | Dictamen | Evidencia y alcance |
|---|---|---|
| R1 | Cumple | [Instalación limpia y ensayo HTTP](verificacion_final_gate3.md) con ocho PDF, puerto 18074 y cita de construcción en p. 19. Chat simulado en la copia nueva y [generación real del despliegue](demo_gate3_mejorado_v3.mp4#t=123). |
| R2 | Cumple | [Modelo](../src/llm.py), [plantilla](../src/prompts.py) y [as_retriever](../src/rag_indexer.py). El recuperador LangChain se utiliza con Chroma. SQLite es el modo inicial. |
| R3 | Cumple | [ServicioRAG](../src/rag_cadena.py) encadena controles en orden fijo. RAG recupera evidencia antes de generar para que el usuario pueda contrastar cada cita. |
| R4 | Cumple | [Plantilla](../src/prompts.py) con roles separados y [pruebas de tratamiento de la respuesta](../tests/test_rag_cadena.py). |
| R5 | Cumple | [Filtro](../src/prevencion_prompt_inyection.py) antes del modelo. HTTP 400 reproducido. [Bloqueo en la demo](demo_gate3_mejorado_v3.mp4#t=163). |
| R6 | Cumple en Windows | Seis casos simulados en [corpus](corpus/). Se indexaron 41 fichas dos veces, con cero altas en la segunda ejecución. La búsqueda devolvió CON_declarada.txt primero. Las fichas simuladas se excluyen de las citas técnicas. |
| R7 | Cumple | [FastAPI](../api/main.py), [Pydantic](../api/esquemas.py) y [errores](../api/errores.py). Uvicorn devolvió 200 en salud, Swagger y catálogo. Consulta 200, bloqueo 400 y validación 422 en la [prueba local](../scripts/verificar_gate3.py). |
| R8 | Cumple | 89 pruebas aprobadas con pytest -v. [Cadena](../tests/test_rag_cadena.py), [seguridad y API](../tests/test_api.py), [índice](../tests/test_rag_indexer.py) y [PDF](../tests/test_pdf.py). |
| R9 | Cumple | [README](../README.md), diagramas de esta página, [modelo y parámetros](cierre_gate3_mejorado.md). |
| R10 | Cumple en el alcance revisado | .env ignorado y sin historial por ese nombre. Clave vacía en [.env.example](../.env.example). Sin coincidencias de patrones de claves Google, sk- y privadas en los cambios del historial local. Este control no descarta todos los formatos. |
| R11 | Cumple | [Dockerfile](../Dockerfile) y [Compose](../compose.yml) con clave externa. [Docker Desktop](verificacion_final_gate3.md) confirmó servicio activo, salud 200 y corpus.sqlite en el volumen con nombre. No se reconstruyó la imagen en la comprobación final. |
| R12 | Cumple | Dos solicitudes generaron dos líneas JSONL con fecha, pregunta, latencias, tokens y costo. Prueba local sin generación. [Métricas reales anteriores](cierre_gate3_mejorado.md) y [código](../src/metricas.py). |
| R13 | Cumple | [Video v3 de 4 min 45 s](demo_gate3_mejorado_v3.mp4). Incluye la transcripción de Docker, la consulta, el bloqueo y los extractos JSONL. Enlace en [README](../README.md) y [tiempos](matriz_evidencias_video.md). |

## Alcance de la revisión

R1 se comprobó con Python 3.12 en un entorno nuevo y dependencias locales. En R11 se comprobó el servicio Compose existente y su volumen persistente. La reconstrucción forzada es una comprobación complementaria. La transcripción del arranque en R13 procede de Docker Desktop. Los [detalles de ejecución y limitaciones](verificacion_final_gate3.md) permiten distinguir cada prueba de la consulta previa a Gemini.

## Arquitectura de develop

```mermaid
flowchart TD
    A[React o Swagger] --> B[FastAPI y Pydantic]
    B --> C[ServicioRAG]
    C --> D[SQLite FTS5]
    C --> E[Chroma con LangChain]
    F[Ocho PDF autorizados] --> G[Indexación por página]
    G --> D
    G --> E
    C --> H[Gemini para generación]
    C --> I[Registro JSONL]
```

SQLite permite consultar localmente. Chroma aporta recuperación semántica multilingüe. Los fragmentos de 1700 caracteres con solapamiento de 220 conservan juntos el ejemplo de cemento y su condición de entrega. El ensayo con k igual a 3 incluye la referencia de GHG-01 que se pierde con dos resultados. Flash-Lite se eligió por la latencia observada en la muestra. La [evaluación](cierre_gate3_mejorado.md) detalla sus límites.

## Flujo de consulta

```mermaid
flowchart TD
    A[Validar entrada] --> B{¿Patrón sospechoso?}
    B -->|Sí| C[Bloquear]
    B -->|No| D[Recuperar y filtrar pasajes]
    D --> E{¿Hay evidencia utilizable?}
    E -->|No| F[Abstenerse]
    E -->|Sí| G{¿Solo fuentes?}
    G -->|Sí| H[Devolver pasajes]
    G -->|No| I[Preparar prompt y generar]
    I --> J[Validar citas o rechazar salida]
    C --> K[Registrar intento]
    F --> K
    H --> K
    J --> K
```

## Repetir R6 y R8 sin PDF ni llamadas a Gemini

Desde PowerShell con el entorno instalado en Windows. La imagen Docker de develop utiliza los PDF y no incorpora las fichas.

```powershell
.\.venv\Scripts\python.exe -m src.rag_indexer --local
.\.venv\Scripts\python.exe -m src.rag_indexer --local
.\.venv\Scripts\python.exe -m src.rag_indexer --local --buscar "cemento gris a la salida de planta"
.\.venv\Scripts\python.exe -m pytest -v
```
