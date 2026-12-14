# Etapa 5 | Evaluación del RAG y pruebas

> Archivo histórico de la [entrega con 41 fichas](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/tree/6942299c9ad1f70c51c49c5b7c080f62598ebd9e). Para la versión con ocho PDF, consulta la [revisión de develop](revision_obligatorios.md).

**Cierre del 14 de diciembre de 2026.** En los dos casos de control se encontró la ficha esperada y la respuesta real citó el pasaje que respalda la unidad declarada. Pasaron las 37 pruebas automatizadas. Esta evaluación cubre dos preguntas puntuales, una sobre un producto y otra sobre un servicio.

## Qué se evaluó

Se usaron las mismas preguntas de las búsquedas de la etapa 2 y de las consultas HTTP de la etapa 4. Se mantuvieron las 41 fichas de HuellaChile v2, el tamaño de fragmento de 600 caracteres, el solapamiento de 80 y `k = 4`. El buscador técnico excluye los seis casos ficticios.

| Caso | Pregunta | Criterio de aceptación |
|---|---|---|
| C1 | ¿Qué unidad declarada corresponde al cemento gris a la salida de planta? | Encontrar [CON_declarada.txt](corpus/CON_declarada.txt) entre las cuatro fichas y citar el pasaje que indica una tonelada a la salida de planta. |
| C2 | ¿Qué unidad declarada se usa para el servicio de mantención en minería? | Encontrar [MIN_servicio.txt](corpus/MIN_servicio.txt) entre las cuatro fichas y citar el ejemplo de una hora ejecutada, con las condiciones que precise el contrato. |

## Recuperación documental

La posición indica el lugar de la ficha esperada en la lista. Para calcular la tasa de aciertos en los primeros *k* resultados (Hit@k), se divide la cantidad de consultas que recuperan la ficha esperada en esas posiciones por el total de consultas.

| Búsqueda | C1 | C2 | Hit@1 | Hit@4 |
|---|---:|---:|---:|---:|
| Local por coincidencia de palabras, repetida en esta etapa | 1 | 2 | 1/2 | 2/2 |
| Embeddings de Gemini, [búsquedas de la etapa 2](evidencia_R6.md) | 1 | 1 | 2/2 | 2/2 |

En la búsqueda local de mantención, la primera ficha trata la unidad de forma general y la segunda contiene el ejemplo minero. Con un solo resultado local se perdería el respaldo específico. Se conserva `k = 4` para mantener la configuración evaluada. Dos casos son insuficientes para determinar el valor óptimo o estimar la precisión del sistema en otros temas.

## Respuestas reales y citas

Se revisó cada afirmación de las [respuestas de Swagger de la etapa 4](validacion_etapa_4.md) contra el fragmento citado. El índice de la cita identifica su posición en el contexto de esa respuesta. Las listas completas de resultados de la etapa 2 corresponden a búsquedas independientes.

| Caso | Respuesta de Gemini resumida | Comprobación manual | Resultado |
|---|---|---|---|
| C1 | 1 tonelada de cemento gris a la salida de planta [1]. | La sección 1.6.3, tabla 4, pp. 19 a 20, contiene la cantidad y el punto de entrega. La ficha lo presenta como ejemplo para ese caso. | Aprobado |
| C2 | Una hora de mantención ejecutada [1]. El contrato precisa las condiciones y el conteo [1]. | El capítulo 4, tabla 4, pp. 30 a 33, respalda tanto la unidad como la precisión contractual. | Aprobado |

Los dos registros locales correspondientes (05:02:58 y 05:06:47 UTC) muestran `respondida` con `gemini-3.6-flash` y plantilla `hcp_v1`. El contenido se comprobó en las respuestas de Swagger. El registro JSONL permite cotejar estado y métricas. Se reutilizaron estas ejecuciones sin consumir cuota adicional.

## Casos de control y límites

En la [etapa 3](validacion_etapa_3.md), la consulta por el factor eléctrico de 2035 terminó en aclaración y evitó inventar un valor (PF04). El intento de cambiar las instrucciones quedó bloqueado antes de la búsqueda, con cero tokens (PF05). Estos controles se revisaron por separado y quedan fuera del cálculo de Hit@k.

Se mantienen dos observaciones. Al orientar un estudio abierto faltó precisar una unidad medible (PF03). En el tercer turno de una conversación se perdió el producto inicial (PF06). Para reproducir la demostración conviene incluir el producto o servicio y el límite del estudio en la pregunta.

## Cómo repetir las pruebas sin usar Gemini

En PowerShell, desde la raíz del proyecto, el primer comando muestra las cuatro fichas de cada caso y la posición de la esperada. El segundo ejecuta todas las pruebas, incluidos esos dos casos.

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_rag_cadena.py::test_cadena_con_chroma -v -s
.\.venv\Scripts\pytest.exe -v
```

El ensayo local usa Chroma temporal y un chat simulado que selecciona la ficha por nombre. Verifica la separación de roles, la recuperación, la numeración, las páginas, la sección y la presencia de la unidad en el fragmento citado. La calidad de la redacción de Gemini se evalúa en la revisión manual anterior.

| Archivo | Cobertura principal | Aprobadas |
|---|---|---:|
| [test_config.py](../tests/test_config.py) | Configuración y falta de credenciales | 3 |
| [test_rag_indexer.py](../tests/test_rag_indexer.py) | Corpus, reindexación y búsqueda (R6) | 3 |
| [test_rag_cadena.py](../tests/test_rag_cadena.py) | Prompts, bloqueo, citas y métricas (R4, R5 y R12) | 15 |
| [test_api.py](../tests/test_api.py) | Rutas, validación y errores (R7) | 16 |
| **Total (R8)** | **Python 3.12.14 y pytest 9.2.0** | **37/37** |

Para repetir la evaluación con el proveedor, usa las [consultas del README](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/README.md#consulta-desde-swagger) y contrasta las respuestas con los criterios C1 y C2. Estas consultas requieren conexión y pueden consumir cuota.
