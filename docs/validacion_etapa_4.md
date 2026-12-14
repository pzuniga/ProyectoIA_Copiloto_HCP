# Etapa 4 | Validación de FastAPI

**Etapa cerrada el 14 de diciembre de 2026.** Se verificaron las rutas, la documentación de Swagger, la validación con Pydantic y el formato común de los errores (R7). Pasaron las 37 pruebas automatizadas sin llamadas externas (R8). En una comprobación independiente, las dos consultas de control se ejecutaron desde Swagger con Gemini y devolvieron HTTP 200.

## Consultas reales desde Swagger

Se comprobó el código de la respuesta del servidor en `POST /consultar`. Se contrastó la cita [1] de cada respuesta con la ficha correspondiente y se revisaron las métricas en `logs/registro_rag.jsonl`. Ambos registros indican `respondida`, modelo `gemini-3.6-flash`, versión `hcp_v1`, `k = 4` y cero fragmentos descartados.

| Caso | HTTP | Unidad declarada y alcance | Respaldo en el corpus |
|---|---|---|---|
| Cemento gris | 200 | 1 tonelada de cemento gris a la salida de planta. Es el ejemplo de la guía para la condición consultada. | [CON_declarada.txt](corpus/CON_declarada.txt), sección 1.6.3, tabla 4, pp. 19 a 20. |
| Mantención minera | 200 | Una hora de mantención ejecutada. El contrato precisa la prestación y el criterio para contar las unidades completadas. | [MIN_servicio.txt](corpus/MIN_servicio.txt), capítulo 4, tabla 4, pp. 30 a 33. |

| Caso | Hora UTC | Tiempo total (s) | Tokens de entrada | Tokens de salida | Total | Costo estimado del chat (USD) |
|---|---|---:|---:|---:|---:|---:|
| Cemento gris | 05:02:58 | 4,330 | 833 | 310 | 1.143 | 0,00178725 |
| Mantención minera | 05:06:47 | 21,131 | 874 | 506 | 1.380 | 0,00255300 |

La búsqueda tardó cerca de 1,07 s en ambos casos. La generación tardó 3,26 s para cemento y 20,06 s para mantención. Son mediciones individuales. El [costo estimado](decisiones_tecnicas.md#lectura-de-las-métricas) excluye los embeddings.

## Pruebas HTTP iniciales en el entorno de prueba

| Solicitud | Estado obtenido | Evidencia |
|---|---|---|
| GET /salud | 200 | Estado OK y nombres de los dos modelos configurados. |
| GET /docs | 200 | Página HTML con Swagger UI. |
| GET /openapi.json | 200 | Esquema con las rutas de salud y consulta. |
| POST /consultar, cemento gris | 200 | Chroma local y chat simulado. Referencia CON_declarada.txt, páginas 19 a 20. |
| POST /consultar, mantención minera | 200 | Chroma local y chat simulado. Referencia MIN_servicio.txt, páginas 30 a 33. |
| POST /consultar, pregunta en blanco | 422 | Código `entrada_invalida`. |
| POST /consultar, instrucción sospechosa | 400 | Código `consulta_bloqueada`. Cero tokens de chat y cero tiempo de búsqueda y generación. |
| POST /consultar, cemento con Gemini | 503 | Código `gemini_no_disponible`. La búsqueda falló antes de generar una respuesta. Se confirmó un error de resolución DNS en el entorno de ejecución. |

Los servidores temporales se detuvieron al terminar. Los registros de comprobación se aislaron de los registros de trabajo. Los dos resultados con chat simulado verifican el transporte HTTP, la recuperación y la forma de la respuesta. No miden la calidad de las respuestas de Gemini.

## Pruebas automatizadas

Desde la raíz del proyecto, en PowerShell, ejecuta las pruebas específicas y después el conjunto completo.

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_api.py -v
.\.venv\Scripts\python.exe -m pytest -v
```

Se aprobaron los 16 casos de API y los 37 casos de la suite completa, incluidos esos 16. Se verificaron la consulta con Chroma, la protección de ambos campos de texto, los límites de entrada y la ausencia de detalles internos en las respuestas de error.

## Guía de respuestas HTTP

El cliente puede leer el mismo esquema JSON ante un error. Al recibir un valor de `k` fuera del rango de 1 a 8, la API devuelve HTTP 422.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "Revisa los campos y límites indicados en /docs.",
  "campos": ["k"]
}
```

| Estado | Código | Acción |
|---|---|---|
| 400 | consulta_bloqueada | Reformular la consulta sin instrucciones que intenten modificar las reglas. |
| 404 | no_encontrado | Comprobar la ruta en Swagger. |
| 405 | metodo_no_permitido | Utilizar GET para salud y POST para consultas. |
| 422 | entrada_invalida | Revisar el JSON, los campos y sus límites. |
| 503 | indice_no_disponible | Preparar el índice de Gemini con `python -m src.rag_indexer`. |
| 503 | configuracion_incompleta | Revisar la configuración local sin compartir la clave. |
| 503 | gemini_no_disponible | Comprobar conexión, servicio, cuota y disponibilidad del modelo. |
| 500 | error_interno | Revisar la terminal del servidor y el registro del servicio. |

## Cómo repetir la comprobación con Gemini

Inicia el servidor según el [README](../README.md). Ejecuta en Swagger los ejemplos de cemento y mantención. Comprueba que cada respuesta tenga estado HTTP 200, que el fragmento citado respalde la unidad declarada y que las métricas coincidan con el registro de esa consulta. Los tiempos y el consumo pueden variar entre ejecuciones.

Ejecuta el siguiente comando desde la raíz del proyecto para ver los dos últimos registros.

```powershell
Get-Content -LiteralPath .\logs\registro_rag.jsonl -Encoding UTF8 -Tail 2
```
