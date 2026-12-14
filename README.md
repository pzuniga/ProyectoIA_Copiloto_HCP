# Copiloto HCP | Gate 3

El proyecto orientará a empresas chilenas en la preparación de estudios de huella de carbono de productos y servicios. Los casos elegidos son cemento gris y mantención de equipos mineros.

**Etapa 2 completada.** El indexador guardó 41 fichas de HuellaChile v2 en Chroma con embeddings de Gemini. Al repetir la carga, las 41 permanecieron sin cambios. Las búsquedas sobre cemento y mantención minera recuperaron la ficha esperada en primer lugar. La [evidencia de R6](docs/evidencia_R6.md) distingue las búsquedas con Gemini de las pruebas locales.

## Verificar el entorno existente en Windows

Desde PowerShell, en la carpeta del proyecto, ejecuta estos comandos. Puedes usar el intérprete del entorno directamente, sin activar scripts.

```powershell
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -v
```

Las pruebas verifican la configuración, el manejo de credenciales ausentes, la integridad del corpus, la actualización del índice y la recuperación documental (R6). Usan una base temporal y funcionan sin credenciales ni llamadas a Gemini.

## Instalar una copia nueva

Usa Python 3.12 de 64 bits. Si el comando `py -3.12` no está registrado, sustituye esa parte por la ruta a tu intérprete Python 3.12. Abre PowerShell en la raíz de la copia.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path -LiteralPath .env)) { Copy-Item -LiteralPath .env.example -Destination .env }
```

Ejecuta después los tres comandos de verificación. El entorno de trabajo se preparó con Python 3.12.14 y paquetes disponibles en la caché local. La instalación desde el índice público queda pendiente de comprobación.

## Indexar y buscar sin conexión (R6)

Desde la raíz del proyecto, ejecuta los comandos en orden. La segunda ejecución del indexador comprueba que los fragmentos existentes se reutilizan.

```powershell
.\.venv\Scripts\python.exe -m src.rag_indexer --local
.\.venv\Scripts\python.exe -m src.rag_indexer --local
.\.venv\Scripts\python.exe -m src.rag_indexer --local --inspeccionar
.\.venv\Scripts\python.exe -m src.rag_indexer --local --buscar "¿Qué unidad declarada corresponde al cemento gris a la salida de planta?"
.\.venv\Scripts\python.exe -m src.rag_indexer --local --buscar "¿Qué unidad declarada se usa para el servicio de mantención en minería?"
```

Con el índice vacío se registran 41 fragmentos. Al repetir el comando se esperan 0 nuevos y 41 sin cambios. Cada búsqueda muestra el archivo, las páginas del PDF y el contenido de hasta cuatro fragmentos. Consulta la [evidencia de ejecución](docs/evidencia_R6.md).

El modo `--local` compara frecuencias de palabras en una colección de prueba en `chroma_db/prueba_local`. Permite verificar la persistencia y la búsqueda sin consumir cuota. El orden de los resultados puede diferir del obtenido con Gemini.

## Configurar Gemini

Completa `GEMINI_API_KEY` en el archivo local `.env` o define la variable en el entorno. El archivo `.env.example` se distribuye sin credenciales. Evita guardar claves reales en archivos versionados. Se comprobó el servicio de embeddings. La generación de respuestas con el modelo de chat se probará en la etapa 3.

Con la clave y conexión disponibles, ejecuta el indexador sin `--local`. Gemini recibe los fragmentos nuevos y el texto de cada búsqueda para generar sus vectores. Estas operaciones pueden consumir cuota. La colección de Gemini permanece separada de la prueba local.

```powershell
.\.venv\Scripts\python.exe -m src.rag_indexer
.\.venv\Scripts\python.exe -m src.rag_indexer
.\.venv\Scripts\python.exe -m src.rag_indexer --inspeccionar
.\.venv\Scripts\python.exe -m src.rag_indexer --buscar "¿Qué unidad declarada corresponde al cemento gris a la salida de planta?"
.\.venv\Scripts\python.exe -m src.rag_indexer --buscar "¿Qué unidad declarada se usa para el servicio de mantención en minería?"
```

| Parámetro | Valor inicial | Uso |
|---|---|---|
| MODELO_CHAT | gemini-3.6-flash | Generación de respuestas |
| MODELO_EMBEDDINGS | models/gemini-embedding-001 | Representación vectorial |
| CHUNK_SIZE | 600 | Caracteres por fragmento |
| CHUNK_OVERLAP | 80 | Caracteres compartidos entre fragmentos contiguos |
| K_POR_DEFECTO | 4 | Máximo inicial de fragmentos por consulta |
| TIPO_BUSQUEDA | similarity | Recuperación por similitud |

## Decisiones de diseño

El Copiloto HCP combinará una cadena de pasos con recuperación documental (RAG). Para una consulta sobre la unidad declarada del cemento, por ejemplo, la cadena buscará los fragmentos pertinentes de la guía de construcción antes de generar la respuesta. Como la secuencia está definida de antemano, el flujo puede ejecutarse sin un agente.

`src/config.py` centraliza las rutas, los modelos y los parámetros de búsqueda. `src/llm.py` crea cada cliente de Gemini al usarlo por primera vez y lo reutiliza en las consultas siguientes. Así se puede verificar la configuración local sin una clave de API.

El [catálogo](docs/catalogo_corpus.json) vincula las 35 síntesis técnicas con ocho documentos de origen y distingue seis casos ficticios. El indexador conserva el nombre de cada TXT, la sección y las páginas disponibles. La búsqueda técnica excluye las fichas `SIM` para evitar atribuir datos de un ejercicio a una guía. El [mapa del corpus](docs/corpus_hcp.md) y las [preguntas de control](docs/pruebas_corpus.md) sirven de apoyo a la evaluación.

Las fichas caben completas en 600 caracteres. El solapamiento de 80 caracteres se aplica al dividir textos más extensos. Se recuperan hasta cuatro fragmentos para revisar varias fuentes sin enviar el corpus completo al modelo.

El indexador valida el catálogo y los archivos antes de actualizar Chroma. Identifica cada fragmento mediante una huella SHA-256 del contenido y los metadatos. Guarda las versiones nuevas antes de retirar las obsoletas de la colección seleccionada. Para actualizar el corpus se deben mantener sincronizados los TXT de `docs/corpus` y el catálogo.

Los PDF originales permanecen en su carpeta de origen. El entorno, los secretos, los registros y el índice quedan excluidos de Git.

## Estructura de los módulos Python

Cada archivo comienza con una descripción breve. A continuación se agrupan las importaciones de la biblioteca estándar, las dependencias externas y los módulos del proyecto, en ese orden. Cada importación lleva un comentario breve en español. Todas se declaran al inicio, antes de las constantes y del código ejecutable.

Cada clase, función o método incluye una cadena de documentación breve que explica su propósito. Las mismas convenciones se aplican a las pruebas.

## Próximas etapas

1. Integrar la cadena RAG, las citas, la prevención de inyección y las métricas.
2. Exponer el servicio en FastAPI y completar las pruebas sin llamadas al modelo.
3. Verificar Docker Compose, documentación, diagramas y video de hasta cinco minutos.

El cálculo de emisiones, Atlas GEI, la interfaz propia, los agentes y la memoria persistente quedan para después del Gate 3.
