# Copiloto HCP | Memoria conversacional de nivel 2

**Pablo Zúñiga N. · Accenture y Skillnest · Especialización en Inteligencia Artificial para Roles Emergentes**

**Desarrollo posterior al Gate 3.** En `develop`, el Copiloto recuerda los cinco últimos intercambios por modo en cada pestaña. [Cómo usar y comprobar la memoria](docs/memoria_nivel_2.md). El [Gate 3 entregado en GitHub](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/tree/gate3-final) conserva la versión `175e6ee`. El video y las evidencias académicas describen esa versión.

[**Ver video v3 (4 min 45 s)**](docs/demo_gate3_mejorado_v3.mp4) · [Subtítulos SRT](docs/demo_gate3_mejorado_v3.srt) · [Guion](docs/guion_gate3_mejorado.md) · [Marcas de tiempo R1 a R13](docs/matriz_evidencias_video.md) · [Recursos de edición](docs/edicion_gate3_v3.zip)

El Copiloto permite consultar ocho PDF y contrastar cada respuesta técnica con la página citada. El [QR del video](docs/qr_repositorio.png) abre `main`, que conserva la entrega académica. La [entrega original (6942299)](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/tree/6942299c9ad1f70c51c49c5b7c080f62598ebd9e) sigue disponible en el historial.

**Para evaluar el proyecto sin PDF ni clave**, sigue la [comprobación con las 41 fichas incluidas](#comprobar-el-proyecto-sin-pdf-ni-clave). Esta prueba usa Chroma y un modelo simulado.

**Gate 3 · Revisión interna.** Los [13 requisitos](docs/revision_obligatorios.md) cuentan con evidencia. El [acta de comprobación](docs/verificacion_final_gate3.md) distingue la instalación limpia en Windows, las pruebas simuladas y el servicio observado en Docker Desktop. Las comprobaciones del acta corresponden al cierre de Gate 3. La evaluación del curso sigue a cargo del equipo docente.

## Demostración con Gemini 3.5 Flash-Lite

El video v3 usa capturas de la consulta de cemento gris, la tabla 4 de la página 19, el bloqueo de instrucciones y extractos del registro JSONL. El video combina la instalación local con Uvicorn y la demostración previa de Gemini con SQLite en el puerto 8002. Los datos de arranque y montaje se transcribieron de Docker Desktop. La búsqueda con Chroma se evaluó de forma independiente. La narración sintética y la edición se realizaron con asistencia de IA. El video incluye subtítulos visibles. Si se abre el SRT por separado, se duplicará el texto en pantalla.

Se conservan el [video v2](docs/demo_gate3_mejorado_v2.mp4), la [primera edición de develop (2 min 40 s)](docs/demo_gate3_mejorado.mp4) y el [video original (2 min 23 s)](docs/demo_copiloto_hcp.mp4). Las evidencias del despliegue original corresponden al commit `6942299`.

Consulta el [informe de ensayos y comprobación de Docker](docs/cierre_gate3_mejorado.md). El modelo predeterminado es `gemini-3.5-flash-lite`. En instalaciones anteriores actualiza `MODELO_CHAT` en `.env` y revisa si la sesión de PowerShell sobrescribe el valor. Reinicia el servicio y verifica `modelo_chat` en `/salud`.

## Conversación temporal

En **Buscar en PDF**, escribe «Estoy desarrollando una HCP de cemento gris a la salida de planta». Envíalo y luego pregunta «¿Cuál es mi unidad declarada?» y «¿Qué producto estoy evaluando?» por separado. La primera pregunta recupera fuentes y la segunda recuerda tu declaración sin gastar tokens. Para obtener una respuesta técnica redactada, repite la secuencia en **Con Gemini**. Cada modo tiene su propio historial.

Abre **Consultas anteriores** para revisar las referencias de cada intercambio. **Nueva conversación** o recargar la página elimina los dos historiales de la pestaña. Los registros técnicos de preguntas permanecen en el equipo.

En la consola usa `python -m src.rag_cadena --conversar --solo-fuentes` y escribe `/nueva` para cambiar de caso. Cada cliente mantiene su propia memoria. FastAPI sigue atendiendo cada petición de forma independiente.

Para empezar, abre **Preguntas para empezar mi proyecto**. Elige una de las cinco preguntas, adáptala a tu producto y pulsa **Consultar**. Las referencias abren el pasaje original. **Detalles de la consulta** muestra tiempos y, cuando se genera una respuesta, tokens y costo estimado.

| Entorno | Acceso | Uso |
|---|---|---|
| React y Vite en Windows | [5173](http://127.0.0.1:5173/) | [Guía de desarrollo](frontend/README.md). Vite reenvía las consultas a FastAPI en 8014 |
| Docker Compose | [8002](http://127.0.0.1:8002/) | FastAPI sirve React y la API en el mismo puerto. [Comprobación de despliegue](docs/cierre_gate3_mejorado.md#comprobar-docker-en-windows) |

## Validaciones de desarrollo

La última ejecución local aprobó 121 pruebas de Python y 18 de JavaScript. En la raíz ejecuta `.\.venv\Scripts\python.exe -m pytest -q`. En `frontend` ejecuta `node --test`. El [diagrama de arquitectura y el flujo de consulta](docs/revision_obligatorios.md#arquitectura-de-develop) describen la entrega académica. La [ampliación de la cadena](docs/memoria_nivel_2.md) documenta el cambio posterior.

En 20 preguntas, el Recall@4 por página de SQLite pasó de 52,5 % a 57,5 % al [conservar el número de categoría](docs/continuidad_gate3.md) y llegó al 77,5 % con el [glosario bilingüe](docs/evaluacion_multilingue.md#sqlite-con-glosario-en-develop). Chroma obtuvo 92,5 % en un ensayo anterior. Las cifras miden recuperación de páginas. La exactitud de la respuesta requiere una evaluación aparte.

- [Etapa 8. Interfaz y consultas sobre los PDF](docs/validacion_etapa_8.md)
- [Etapa 9. Lectura del volumen de Docker en c6abc3f](docs/validacion_etapa_9.md)
- [Etapa 10.1. Resultados de recuperación](docs/validacion_etapa_10_1.md), [criterios de evaluación](docs/banco_evaluacion.md) y [20 preguntas de referencia](docs/banco_hcp_v1.json)
- [Etapa 11. Recuperación multilingüe y evaluación por fragmento](docs/evaluacion_multilingue.md)
- [Etapa 11.3. Seis respuestas reales, tiempos y plan de mejoras](docs/validacion_etapa_11_3.md)

Para repetir la medición con el índice local preparado, ejecuta `.\.venv\Scripts\python.exe -m src.evaluacion_rag`. El evaluador mide la recuperación por página y por fragmento. Guarda cada ensayo por separado y conserva el último resultado de SQLite en `logs/evaluacion_rag.json` sin llamar a Gemini.

## Comprobar el proyecto sin PDF ni clave

Esta ruta usa las 41 fichas incluidas, Chroma local, un modelo simulado y una carpeta temporal. Verifica dos indexaciones, las rutas de la API, la referencia de cemento, el bloqueo, la validación de entrada y dos registros JSONL. No llama a Gemini. En PowerShell desde la raíz del proyecto con Python 3.12, ejecuta los siguientes comandos.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m scripts.verificar_gate3
.\.venv\Scripts\python.exe -m pytest -v
```

La comprobación debe informar 41 fichas, HTTP 200, 400 y 422 y dos registros. El chat simulado aporta texto y consumo ficticios. Para consultar los PDF en la aplicación, continúa con la preparación de documentos. El modelo real requiere una clave externa y permiso para compartir los fragmentos.

## Preparar los documentos

Crea la carpeta `datos/pdf` en la raíz del proyecto. Copia allí una versión autorizada de cada PDF de la lista `fuentes` del [catálogo](docs/catalogo_corpus.json). Se aceptan nombres con o sin el sufijo de descarga, como `(1)`. El indexador comprueba el nombre y la cantidad de páginas. Si faltan archivos o se repite alguno de los ocho, conserva el último índice válido.

| Documento | Páginas del PDF | Páginas con texto |
|---|---:|---:|
| GHG Protocol Product Standard | 148 | 148 |
| Manual de proveedor minero | 57 | 57 |
| Guía HCP de construcción | 123 | 123 |
| Guía HCP de proveedores mineros | 119 | 119 |
| Guía para verificadores | 29 | 29 |
| NCh-ISO 14067:2019 | 68 | 68 |
| PACT Methodology v3.0 | 98 | 98 |
| Alcance 3 de la industria del cobre | 57 | 53 |
| **Total** | **699** | **695** |

Las páginas 2, 7, 17 y 22 de la guía de alcance 3 contienen fotografías. La búsqueda cubre el texto extraíble. Las figuras y las tablas complejas requieren revisar el original.

## Ejecutar en Windows con Python 3.12

Desde PowerShell, en la raíz de una copia nueva del proyecto, ejecuta los siguientes comandos. Si ya tienes un entorno virtual, omite su creación.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python.exe -m src.indice_pdf
.\.venv\Scripts\python.exe -m uvicorn api.main:app --host 127.0.0.1 --port 8014
```

Mantén abierta la terminal. En otra, desde la raíz, ejecuta los comandos siguientes para abrir [React](http://127.0.0.1:5173/). Necesitas Node.js y npm. El puerto 8014 por sí solo conserva la interfaz anterior de `api/web`.

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev
```

El acordeón **Documentos disponibles** muestra la cobertura del índice. Elige un ejemplo o escribe una pregunta y pulsa **Consultar**. Usa Mayús + Enter para insertar un salto de línea.

- **Buscar en PDF** es el modo inicial de la interfaz. Busca localmente y muestra los extractos, el nombre del archivo y la página física. Funciona sin clave.
- **Con Gemini** resuelve localmente la declaración y el recuerdo del producto cuando reconoce esas frases. Para responder consultas técnicas envía al proveedor la pregunta, hasta cinco intercambios previos de ese modo, los fragmentos seleccionados y las instrucciones para redactar la respuesta con citas. Requiere conexión y `GEMINI_API_KEY` en `.env`. Puede generar costos. Úsalo solo con documentos que puedas compartir con el proveedor.

Los PDF, el índice en `datos/indice`, la clave y los registros de `logs/` quedan fuera de Git. El registro incluye la pregunta y las métricas. Evita introducir datos sensibles. El servicio está pensado para uso local.

## Ejecutar con Docker

Con los ocho PDF en `datos/pdf` y Docker Desktop activo, ejecuta desde la raíz del proyecto. La búsqueda local puede funcionar con la plantilla sin clave. Para generar con Gemini completa `GEMINI_API_KEY` en el archivo local antes de arrancar.

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
docker compose config --quiet
docker compose up -d --build --wait api
docker compose ps
Invoke-RestMethod -Uri http://127.0.0.1:8002/salud
```

Abre [Copiloto HCP](http://127.0.0.1:8002/). Docker compila React con Node 24 y copia solo la interfaz compilada a la imagen Python. El proyecto de Compose se llama `copiloto-hcp-dev`. Monta los PDF en modo de solo lectura, reconstruye el índice en un volumen propio al arrancar y escribe los registros en `logs/desarrollo`. Para detenerlo usa `docker compose down` desde esta rama.

## Consultar GHG Protocol y PACT desde el español

Desde la versión 0.7.2, SQLite reconoce términos técnicos cuando se nombra GHG Protocol o PACT. Usa **Buscar en PDF** para revisar las páginas sin llamadas a Gemini. En **Detalles de la consulta**, la fila **Glosario bilingüe** indica la fuente cuando se aplicaron las equivalencias. Con SQLite activo, **Con Gemini** usa la misma búsqueda local y envía el contexto al modelo para redactar la respuesta. [Prueba de tres fragmentos](docs/evaluacion_multilingue.md#sqlite-con-glosario-en-develop).

Para actualizar la imagen local desde `develop`, ejecuta `docker compose up -d --build --wait api`. Comprueba la versión en [Swagger](http://127.0.0.1:8002/docs) y recarga [la aplicación](http://127.0.0.1:8002/) con Ctrl+F5.

### Búsqueda semántica opcional con Chroma

En **Con Gemini**, la opción `BUSQUEDA_PDF=chroma` permite enviar la consulta de búsqueda (incluidas preguntas previas en los seguimientos) al modelo de embeddings y buscar por similitud en los ocho documentos. El prompt pide redactar en español aunque la evidencia esté en inglés. Las citas conservan el pasaje original y su página. **Buscar en PDF** siempre usa SQLite en el equipo.

La configuración inicial sigue en `BUSQUEDA_PDF=sqlite`. La preparación con `--gemini` envía al proveedor el texto de los fragmentos pendientes de los ocho PDF y puede generar costos. Requiere permiso para compartir ese contenido. Los PDF y las bases permanecen en el equipo. Para probar sin enviar información, usa `--local` (vectores simulados, sin capacidad multilingüe).

Con SQLite ya preparado, elige un solo entorno para evitar pagar dos veces por la misma indexación. En Windows ejecuta `python -m src.vectores_pdf --local` o, con autorización, `python -m src.vectores_pdf --gemini`. En Docker, reconstruye el servicio y usa `docker compose exec api python -m src.vectores_pdf --gemini` para prepararlo en el volumen de desarrollo. Los lotes guardados se reutilizan al repetir el comando.

Después de evaluar el índice real, puedes cambiar `BUSQUEDA_PDF=chroma` en `.env` y reiniciar Uvicorn o recrear el servicio con `docker compose up -d --force-recreate --wait api`. Para volver al buscador anterior usa `sqlite` y repite el reinicio. Si cambian los PDF o el modelo, actualiza primero SQLite y después los vectores. La API devuelve 503 si detecta una colección incompleta.

## Cómo funciona la búsqueda

El indexador separa el texto por página y lo divide con LangChain en fragmentos de hasta 1.700 caracteres, con un solapamiento de hasta 220. Este tamaño mantiene juntos el ejemplo de cemento gris y la condición de entrega. Con las versiones indicadas se obtuvieron 1.281 fragmentos al indexar y al repetir el proceso.

SQLite FTS5 ordena las coincidencias por relevancia (BM25). La búsqueda ignora tildes y evita enviar los documentos completos a un servicio de embeddings. Fuera de los conceptos del [glosario](src/glosario_pdf.py), la búsqueda depende de las palabras utilizadas. En esos casos puede ayudar escribir los términos en inglés. Al actualizar los documentos, vuelve a ejecutar `python -m src.indice_pdf` o reinicia el contenedor.

La API valida la entrada y filtra los fragmentos antes de generar. Cuando se omite `k`, el valor predeterminado de la API es 4 y puede cambiarse con `K_POR_DEFECTO`. La [interfaz React](frontend/src/api/cliente.js) solicita tres pasajes. El ensayo por página utiliza cuatro posiciones. En consultas como «categoría 3», SQLite también puntúa la frase completa. La numeración de las citas permite contrastar la respuesta con el PDF. Una cita válida por sí sola no garantiza que la conclusión sea correcta.

## Etapa 12.1 | Interpretación de las fuentes

La [versión anterior del prompt](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/163cf0f876affecf0bd9d0343401be1b0227cb44/src/prompts.py) y las [seis respuestas de referencia](docs/validacion_etapa_11_3.md) permiten comparar el cambio. En [hcp_pdf_v5](src/prompts.py) el mensaje de sistema pide conservar el carácter de cada afirmación y las negaciones, identificar ejemplos y citar las condiciones y excepciones presentes en la evidencia. La versión v5 añade cinco ejemplos genéricos de traducción al mensaje de sistema. Se conservan el mensaje humano, el recuperador y el formato de las citas.

Para probar PACT-02 con el índice real de Windows ya preparado, ejecuta en PowerShell desde la raíz del proyecto y con el entorno virtual activo. El ajuste de búsqueda se aplica a esa sesión. La consulta usa Gemini y puede generar costos.

```powershell
$env:BUSQUEDA_PDF = "chroma"
python -m src.rag_cadena "En PACT v3.0, ¿cómo se trata el peso del envase en la unidad declarada y cómo se tratan sus emisiones en la huella del producto?" --k 3
```

Comprueba que las métricas indiquen `hcp_pdf_v5`, `chroma` y k = 3. La respuesta debe distinguir la exclusión del peso del envase de la recomendación de incluir sus emisiones, con respaldo en la página 28. Como contraste, en GHG-01 debe mantener la obligación de recoger datos primarios para los procesos propios o controlados. Si cambia la evidencia recuperada, registra esa diferencia al comparar con la versión anterior.

Para R4 y R8, las [pruebas de la cadena](tests/test_rag_cadena.py) comprueban qué reglas recibe el modelo simulado, la separación de roles, la conservación del pasaje y la versión registrada. La revisión de la respuesta real requiere ejecutar la consulta y contrastarla con la fuente.

### Etapa 12.1.5 | Diagnóstico de errores (R7, R8 y R12)

En la revisión de PACT-02 con v4, la respuesta excluyó el peso del envase y recomendó incluir sus emisiones, con cita de la página 28. En GHG-01 fallaron dos consultas durante la generación (221,06 y 244,37 s totales). Solo en la segunda se confirmó HTTP 503 de Gemini. El [ensayo posterior con v5](docs/cierre_gate3_mejorado.md) confirmó la obligación en dos de tres intentos.

Cuando falla una consulta, revisa el último registro en PowerShell sin imprimir la pregunta.

```powershell
Get-Content logs/registro_rag.jsonl -Tail 1 -Encoding UTF8 |
    ConvertFrom-Json |
    Select-Object estado, etapa_error, tipo_error, codigo_http_proveedor, tiempo_ms, tokens, costo_estimado_usd
```

Para los errores nuevos, `etapa_error` distingue seguridad, búsqueda, armado del prompt y generación. Se guarda el nombre de la excepción y el código HTTP del proveedor si se conoce. Un valor nulo en tokens o costo indica consumo desconocido. El registro cuenta consultas al servicio RAG, no los intentos internos del cliente.

La consola y FastAPI usan mensajes predefinidos. La API conserva HTTP 503 para la dependencia no disponible y distingue el código original de Gemini en el mensaje cuando existe. Un error interno inesperado conserva HTTP 500. Se mantienen los reintentos y tiempos de espera del cliente.

Para reproducir el diagnóstico sin llamar al proveedor, ejecuta `python -m pytest -q tests/test_rag_cadena.py tests/test_api.py -k "fallo_generacion or gemini_503 or fallo_y_privacidad"`. Estas pruebas aplican el manejo de excepciones y la medición por etapa del módulo 2 (bloques 12, 20 y 28).

## Verificar la instalación en Docker

- [Inventario](http://127.0.0.1:8002/corpus), [salud](http://127.0.0.1:8002/salud) y [Swagger](http://127.0.0.1:8002/docs).
- En `POST /consultar`, usa `{"pregunta":"¿Qué unidad declarada corresponde al cemento gris a la salida de planta?","solo_fuentes":true}`. La API mantiene la generación con Gemini cuando se omite `solo_fuentes`.
- El ejemplo de cemento gris debe recuperar la página 19 de construcción. El de mantención minera debe recuperar la página 33 de proveedores mineros. Ambas unidades son ejemplos sujetos a las condiciones de cada estudio.
- Ejecuta `.\.venv\Scripts\python.exe -m pytest -q` para comprobar la aplicación sin llamadas a Gemini. Las pruebas usan datos de ejemplo y conservan la cobertura de las fichas de Gate 3.
