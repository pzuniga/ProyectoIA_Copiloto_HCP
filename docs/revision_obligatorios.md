# Revisión de requisitos obligatorios de Gate 3

14 de diciembre de 2026 · develop · Código evaluado en `e0c7e9e`, incluido el cambio `102eb1b` para categorías numeradas. Se aplican los 13 criterios de la [matriz de entrega](entrega_gate3.md). Los resultados históricos de main se presentan por separado.

**10 verificados y 3 parciales.** El [video v2](demo_gate3_mejorado_v2.mp4) presenta las evidencias en orden de demostración. La [matriz audiovisual](matriz_evidencias_video.md) recoge el instante de cada indicador.

| ID | Dictamen | Evidencia y alcance |
|---|---|---|
| R1 | Parcial | pip check sin conflictos. FastAPI respondió 200 en modo local y citó la página 19. La [demostración de cemento](demo_gate3_mejorado_v2.mp4#t=103) muestra generación real previa. Falta instalación limpia con los ocho PDF externos. |
| R2 | Cumple | [Modelo](../src/llm.py), [plantilla](../src/prompts.py) y [as_retriever](../src/rag_indexer.py). El recuperador LangChain se utiliza con Chroma. SQLite es el modo inicial. |
| R3 | Cumple | [ServicioRAG](../src/rag_cadena.py) encadena controles en orden fijo. RAG recupera evidencia antes de generar para que el usuario pueda contrastar cada cita. |
| R4 | Cumple | [Plantilla](../src/prompts.py) con roles separados y [pruebas de tratamiento de la respuesta](../tests/test_rag_cadena.py). |
| R5 | Cumple | [Filtro](../src/prevencion_prompt_inyection.py) antes del modelo. HTTP 400 reproducido. [Bloqueo en la demo](demo_gate3_mejorado_v2.mp4#t=163). |
| R6 | Cumple en Windows | Seis casos simulados en [corpus](corpus/). Se indexaron 41 fichas dos veces, con cero altas en la segunda ejecución. La búsqueda devolvió CON_declarada.txt primero. Las fichas simuladas se excluyen de las citas técnicas. |
| R7 | Cumple | [FastAPI](../api/main.py), [Pydantic](../api/esquemas.py) y [errores](../api/errores.py). TestClient obtuvo 200 en salud, Swagger y catálogo. Consulta 200 y bloqueo 400. |
| R8 | Cumple | 89 pruebas aprobadas con pytest -v. [Cadena](../tests/test_rag_cadena.py), [seguridad y API](../tests/test_api.py), [índice](../tests/test_rag_indexer.py) y [PDF](../tests/test_pdf.py). |
| R9 | Cumple | [README](../README.md), diagramas de esta página, [modelo y parámetros](cierre_gate3_mejorado.md). |
| R10 | Cumple en el alcance revisado | .env ignorado y sin historial por ese nombre. Clave vacía en [.env.example](../.env.example). Sin coincidencias de patrones de claves Google, sk- y privadas en los cambios del historial local. Este control no descarta todos los formatos. |
| R11 | Parcial | [Dockerfile](../Dockerfile) y [Compose](../compose.yml) con .env externo y volumen. Configuración válida. Motor inaccesible. Falta reconstruir, arrancar y verificar la persistencia en esta versión. [Procedimiento](cierre_gate3_mejorado.md#comprobar-docker-en-windows). |
| R12 | Cumple | Dos solicitudes generaron dos líneas JSONL con fecha, pregunta, latencias, tokens y costo. Prueba local sin generación. [Métricas reales anteriores](cierre_gate3_mejorado.md) y [código](../src/metricas.py). |
| R13 | Parcial | [Video v2, 4 min 45 s](demo_gate3_mejorado_v2.mp4) con configuración de Compose, consulta, bloqueo y extractos JSONL. Falta mostrar el arranque real de Docker para esta compilación. El [video de main](demo_copiloto_hcp.mp4) acredita otra versión. |

## Comprobación local del montaje

Se reconstruyó en una ubicación temporal el índice SQLite con los ocho PDF autorizados. Dos cargas consecutivas dieron 1.281 fragmentos cada una. Con `solo_fuentes=true` y `k=3`, la pregunta de cemento de la interfaz devolvió HTTP 200 y las páginas 19 (CON), 36 (manual de proveedor) y 51 (CON). La prueba de bloqueo devolvió 400 y se generaron dos registros. Se utilizó el entorno instalado, sin una nueva llamada a Gemini. Las capturas y el consumo real de chat proceden de la ejecución del 14 de diciembre.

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
