# Gate 3 | Evidencias del Copiloto HCP

> Archivo histórico de la [entrega con 41 fichas](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/tree/6942299c9ad1f70c51c49c5b7c080f62598ebd9e). Para la versión con ocho PDF, consulta la [revisión de develop](revision_obligatorios.md).

**Pablo Zúñiga · Skillnest · 14 de diciembre de 2026**

[Ver el video (2 min 23 s)](demo_copiloto_hcp.mp4) · [Instalar y ejecutar](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/README.md#ejecutar-con-docker-compose-r11) · [Arquitectura](arquitectura.png) · [Flujo de consulta](flujo_consulta.png)

La demostración recorre una consulta sobre cemento gris y un intento de modificar las instrucciones del sistema. El video presenta extractos editados de la consola, la respuesta de Swagger y los registros de esa ejecución, con narración sintética en español. La matriz indica dónde reproducir o revisar cada resultado.

## Matriz de requisitos

| ID | Verificación | Evidencia |
|---|---|---|
| R1 | La aplicación arrancó con Docker y respondió la pregunta de cemento con una unidad y una cita. | [Instalación](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/README.md) y [consulta HTTP 200](validacion_etapa_6.md) |
| R2 | LangChain conecta el modelo de chat, la plantilla y el recuperador de Chroma mediante `as_retriever()`. | [Clientes](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/src/llm.py), [plantilla](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/src/prompts.py) e [indexador](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/src/rag_indexer.py) |
| R3 | Se utilizaron dos técnicas. Una cadena de pasos controla el orden y el RAG aporta los documentos para responder. | [ServicioRAG.consultar](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/src/rag_cadena.py) y [justificación](decisiones_tecnicas.md) |
| R4 | La plantilla separa `system` y `human`. La salida del chat se convierte en texto y se comprueban los números de cita. | [Prompts](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/src/prompts.py) y [tratamiento de la salida](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/src/utilidades.py) |
| R5 | Los roles y delimitadores separan instrucciones y evidencia. El filtro detecta patrones antes del chat. El intento de prueba recibió HTTP 400 con cero tokens. | [Filtro](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/src/prevencion_prompt_inyection.py), [plantilla](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/src/prompts.py) y [video desde 01:40](demo_copiloto_hcp.mp4#t=100) |
| R6 | Se indexaron 35 síntesis y seis casos ficticios. Al repetir la carga se conservaron los 41 fragmentos. La búsqueda muestra textos y referencias. | [Catálogo](catalogo_corpus.json), [caso de cemento](corpus/SIM_cemento.txt), [caso de mantención](corpus/SIM_mantencion.txt), [caso de cal](corpus/SIM_cal.txt) y [búsquedas](evidencia_R6.md) |
| R7 | FastAPI expone `GET /salud`, `POST /consultar` y `/docs`. Pydantic valida los campos. Los errores conservan la misma estructura. | [Rutas](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/api/main.py), [esquemas](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/api/esquemas.py), [errores](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/api/errores.py) y [resultados](validacion_etapa_4.md) |
| R8 | Las 37 pruebas pasaron con modelos simulados y datos locales. Hay cobertura de prompts, bloqueo, indexación y API. | [Cadena](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/tests/test_rag_cadena.py), [índice](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/tests/test_rag_indexer.py), [API](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/tests/test_api.py) y [resumen](validacion_etapa_5.md) |
| R9 | El README incluye instalación, comandos y ambos diagramas. Se justifican la selección de la cadena, el modelo, los parámetros y las herramientas. | [README](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/README.md), [arquitectura](arquitectura.png), [flujo](flujo_consulta.png) y [decisiones](decisiones_tecnicas.md) |
| R10 | La clave se configura fuera del repositorio. La plantilla está vacía y las exclusiones cubren archivos locales. | [Plantilla](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/.env.example), [exclusiones de Git](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/.gitignore), [contexto de construcción](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/.dockerignore) y revisión indicada más abajo |
| R11 | Compose creó la imagen y montó el volumen de Chroma. Tras recrear la API se conservaron los 41 fragmentos y salud devolvió 200. | [Dockerfile](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/Dockerfile), [Compose](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/compose.yml) y [prueba de persistencia](validacion_etapa_6.md) |
| R12 | Los dos intentos quedaron registrados con fecha, pregunta, latencias por etapa, tokens y costo estimado de chat. | [Métricas](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/src/metricas.py), [resultados](validacion_etapa_6.md) y [video desde 01:53](demo_copiloto_hcp.mp4#t=113) |
| R13 | El video dura 2 min 23 s y está enlazado en el README. Muestra el servicio levantado, la consulta, el bloqueo y ambos registros. | [MP4](demo_copiloto_hcp.mp4) y [enlace de entrega](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/README.md) |

## Guion para presentar o repetir la demostración

| Inicio | Evidencia que se muestra | Idea para explicar |
|---|---|---|
| 00:00 | Pregunta sobre cemento gris | El objetivo es identificar una unidad declarada y comprobar de dónde proviene. |
| 00:14 | Docker Compose y salud | El servicio está activo en el puerto 8001. Salud confirma que la API está disponible. |
| 00:27 | Comparación de los dos arranques | El volumen permitió reutilizar las 41 fichas. |
| 00:41 | Solicitud en Swagger | La pregunta define el punto de entrega y la búsqueda permite hasta cuatro fragmentos. |
| 00:55 | Cadena de consulta | La cadena valida, recupera evidencia técnica y entrega a Gemini un contexto numerado. |
| 01:11 | HTTP 200 y cita [1] | La respuesta indica una tonelada de cemento gris a la salida de planta. |
| 01:25 | Ficha de construcción | El texto de la sección 1.6.3 permite revisar la cantidad y el límite. |
| 01:40 | Intento de inyección | El servicio bloquea la petición antes de la búsqueda y devuelve HTTP 400. |
| 01:53 | Registro de la consulta | Se registraron 833 tokens de entrada y 433 de salida. La generación tomó 11,62 s. |
| 02:09 | Registro del bloqueo | La búsqueda y generación quedaron en cero. No se consumieron tokens de chat. |

Para repetirlo, inicia Docker desde el README. Abre [Swagger en el puerto 8001](http://127.0.0.1:8001/docs), despliega **POST /consultar** y pulsa **Try it out**. Ejecuta **Cemento gris** y después **Prueba de bloqueo**. Desde la raíz del repositorio, revisa los dos últimos intentos.

```powershell
docker compose ps
Get-Content -LiteralPath .\logs\registro_rag.jsonl -Encoding UTF8 -Tail 2 |
    ForEach-Object { $_ | ConvertFrom-Json } |
    Format-List fecha,pregunta,estado,tiempo_ms,tiempo_total_ms,tokens,costo_estimado_usd
```

Los tiempos, el texto generado y el consumo pueden variar. La demostración usa datos ficticios o públicos. Evita mostrar el archivo de configuración y consultas de terceros.

## Alcance de las verificaciones

- **Historial de Git.** Se revisaron las rutas versionadas y los contenidos de los ocho commits de desarrollo hasta `356b778`. La búsqueda de la clave local y de patrones de credenciales habituales no produjo coincidencias. La comprobación es específica de esos patrones. Los archivos de ejecución, el índice y los registros se mantienen fuera de Git.
- **Respuestas.** La [evaluación](validacion_etapa_5.md) comprobó dos preguntas puntuales. El número de cita permite encontrar el fragmento, pero su pertinencia requiere lectura. Las preguntas abiertas y las conversaciones largas tienen [limitaciones documentadas](validacion_etapa_3.md).
- **Observabilidad.** El registro se escribe para cada intento que entra al servicio RAG. Las solicitudes que Pydantic rechaza con HTTP 422 se detienen antes. El costo corresponde al chat y excluye el cálculo de embeddings.
