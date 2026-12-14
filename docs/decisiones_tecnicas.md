# Cadena de consulta del Copiloto HCP

> Archivo histórico de la [entrega con 41 fichas](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/tree/6942299c9ad1f70c51c49c5b7c080f62598ebd9e). Para la versión con ocho PDF, consulta la [revisión de develop](revision_obligatorios.md).

## Decisiones para Gate 3

| Requisito | Implementación | Comprobación |
|---|---|---|
| R2 y R3 | LangChain conecta el buscador de Chroma, la plantilla y el modelo de chat en una cadena de pasos explícitos. | El caso de cemento y el de mantención usan la misma cadena. |
| R4 | La plantilla `hcp_v1` separa el mensaje fijo del sistema del mensaje del usuario. Se extrae el texto visible de la respuesta. | Las pruebas comprueban los roles, los delimitadores y el tratamiento de bloques de texto. |
| R5 | Roles separados, contexto delimitado y detección previa de instrucciones sospechosas en preguntas y fragmentos. | El bloqueo por consola ocurre antes de la búsqueda. También se verifica que no se llame al modelo si todas las fichas se descartan. |
| R6 | Las búsquedas técnicas excluyen los seis casos ficticios. Los fragmentos conservan el archivo, la sección y las páginas. | [Evidencia de indexación y búsqueda](evidencia_R6.md). |
| R7 | FastAPI expone la salud y la consulta. Pydantic comprueba entradas y respuestas. La API documenta los errores en Swagger. | [Validación de rutas y errores](validacion_etapa_4.md). |
| R8 | Pytest usa una base temporal y un modelo simulado. | Hay pruebas de R4, R5, R6 y R7. La suite de la etapa 4 aprobó los 37 casos. |
| R12 | Cada intento de consulta genera una línea JSONL, incluidos los bloqueos y errores. | Se verifican estados, tiempos, consumo, costos y ocultación básica de datos. Se cotejaron ocho registros de consola, incluidas siete llamadas reales al modelo. |

## Cómo se forma una respuesta

1. Validar la pregunta y, si se conversa por consola, el antecedente del turno anterior.
2. Buscar cuatro fragmentos por similitud. El valor de `k` se puede ajustar entre 1 y 8. Se conservan los parámetros de la etapa 2 porque la ficha esperada quedó primera en las dos consultas de control.
3. Excluir fragmentos sospechosos y numerar los restantes. La plantilla indica que se priorice la guía pertinente al sector y se pida una aclaración si hay ambigüedad.
4. Enviar los mensajes al modelo solo si queda contexto. El modelo debe distinguir la huella del producto del inventario de alcance 3 del comprador.
5. Devolver texto, fuentes utilizadas, citas y métricas. Si faltan referencias válidas, pedir más antecedentes. Solo se admiten preguntas de aclaración sin cita. La presencia de un número válido no demuestra que la fuente respalde la afirmación. Esa revisión forma parte de las dos consultas de control.

Se eligió una cadena porque el recorrido es conocido y no hace falta que el modelo decida qué herramienta ejecutar. El buscador aporta las referencias del corpus. Gemini se usa para la redacción y los embeddings con los clientes ya configurados. La sesión conserva solo la última pregunta aceptada en memoria. Los registros no se usan como historial de conversación.

## Elección de modelos, parámetros y herramientas

| Decisión | Motivo y límite |
|---|---|
| Gemini 3.6 Flash | Permite generar respuestas breves desde LangChain y recuperar el uso de tokens para estimar el costo. Se comprobó la salida en español en ambos casos. No se realizó una comparación entre modelos. |
| Gemini Embedding 001 y Chroma | Las consultas y las fichas se representan con el mismo modelo. Chroma permite guardar la colección en disco, filtrar las fichas ficticias y reutilizar los vectores en el siguiente arranque sin desplegar otro servicio. |
| 600 caracteres por fragmento | Cada ficha de esta versión conserva el texto y el encabezado juntos. Se obtuvieron 41 fragmentos para 41 fichas. |
| Solapamiento de 80 caracteres | Mantiene una parte de la frase anterior si en el futuro una ficha necesita dividirse. Con las fichas actuales no intervino en la recuperación. |
| Cuatro fragmentos por defecto | En los dos casos la búsqueda con Gemini recuperó primero la fuente esperada. En la prueba local de mantención apareció segunda. Cuatro permite contrastar fuentes sin incluir las 35 fichas técnicas en el mensaje. Es un valor inicial, con rango de 1 a 8 en la API. |
| FastAPI, Pydantic y Swagger | El esquema valida la entrada y permite ejecutar los casos desde el navegador. La misma cadena atiende la consola y la API. |
| Docker Compose y JSONL | Un servicio y un volumen bastan para conservar el índice. El registro por línea se puede revisar desde PowerShell sin instalar un sistema de monitoreo. |

## Contrato de la API

La ruta de consulta delega en el mismo servicio que usa la consola. La inyección de dependencias permite sustituir el servicio en las pruebas sin conexiones externas. La API admite preguntas de hasta 1.000 caracteres para incluir el caso empresarial de PF03 y limita el número de fragmentos al rango que admite el indexador. Cada solicitud lleva su propio antecedente opcional, por lo que el servicio puede reutilizar el índice sin compartir el historial de los usuarios.

La ruta de salud responde sin consumir cuota. Las entradas que no cumplen el esquema reciben HTTP 422 antes de entrar en la cadena. Los bloqueos y los fallos durante la consulta quedan en el registro del servicio.

## Lectura de las métricas

El archivo `logs/registro_rag.jsonl` registra la fecha UTC, la pregunta con enmascaramiento básico, el estado, el modelo, el valor de `k`, la versión del prompt y los fragmentos descartados. Los tiempos se expresan en milisegundos. Una etapa omitida dura cero. En el primer uso, la búsqueda incluye la apertura del índice.

La estimación del chat usa los tokens informados por el proveedor. Si no se invoca el modelo, el consumo de chat es cero. Si se invoca y faltan datos, se informa `null`. La tarifa estándar de referencia para texto de Gemini 3.6 Flash es de USD 0,75 por millón de tokens de entrada y USD 3,75 por millón de salida hasta el 31 de diciembre de 2026. Desde el 1 de enero de 2027, los valores publicados son USD 1,50 y USD 7,50. Para otros modelos, el costo se deja sin estimar.

El cálculo multiplica los tokens de cada tipo por su tarifa, suma ambos importes y divide por un millón. No incluye embeddings, caché, descuentos ni créditos gratuitos. Consulta el [tarifario de Gemini](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.6-flash) si cambia el modelo o el precio.

Los patrones de seguridad cubren intentos frecuentes y no garantizan detectar todas las variantes. Los registros son locales, contienen la pregunta y se excluyen de Git. Se deben usar ejemplos sin datos sensibles.

## Estado de la comprobación

La [validación de la etapa 3](validacion_etapa_3.md) confirmó la generación con Gemini en PowerShell para los dos casos de control. La cadena bloqueó la entrada de prueba antes de iniciar la búsqueda. El costo calculado con los tokens de entrada y salida coincide con los registros. Las 21 pruebas automatizadas se aprobaron sin llamadas externas.

En la [etapa 4](validacion_etapa_4.md) se repitieron ambos casos desde Swagger con Gemini. Cada solicitud devolvió HTTP 200 y dejó un registro con estado `respondida`. Las fichas citadas respaldan las dos unidades declaradas en los casos consultados.

La sesión conserva una sola pregunta. En una conversación larga puede perder el producto inicial. En consultas abiertas conviene pedir explícitamente la unidad medible y comprobar que la ficha citada respalda la recomendación.

La [evaluación del RAG](validacion_etapa_5.md) separa la recuperación local de la revisión de respuestas reales. La [prueba con Docker](validacion_etapa_6.md) confirmó el arranque, las consultas y la persistencia. El [índice de evidencias](entrega_gate3.md) reúne los resultados de la entrega.
