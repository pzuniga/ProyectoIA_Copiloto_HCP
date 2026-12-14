# Etapa 4 | Validación de FastAPI

La API respondió con Uvicorn en la dirección local de Windows. Se verificaron el acceso a la documentación, la validación de entradas y los errores. La integración de las consultas con Chroma se probó con vectores locales y respuestas simuladas. La generación real a través de HTTP sigue pendiente por un fallo de resolución DNS en el entorno de prueba.

## Resultados de la prueba HTTP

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

## Comprobación pendiente con Gemini

Inicia el servidor según el [README](../README.md). Ejecuta en Swagger los ejemplos de cemento y mantención. Para cerrar la validación real de la API se esperan dos respuestas HTTP 200 con citas pertinentes, las métricas del proveedor y un registro por consulta. Revisa que el cemento se exprese por tonelada a la salida de planta y la mantención por hora de servicio ejecutada, según la guía y las condiciones del caso.

Para ver los últimos dos registros después de esas consultas, ejecuta desde la raíz del proyecto:

```powershell
Get-Content -LiteralPath .\logs\registro_rag.jsonl -Encoding UTF8 -Tail 2
```
