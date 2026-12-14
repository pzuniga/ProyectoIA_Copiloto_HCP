# Gate 3 · Acta de verificación técnica

**Copiloto de Huella de Carbono de Producto · Pablo Zúñiga N. · 14 de diciembre de 2026**

[Requisitos R1 a R13](revision_obligatorios.md) · [Demostración v3](demo_gate3_mejorado_v3.mp4) · [Evidencias por minuto](matriz_evidencias_video.md)

Se revisaron los 13 criterios de la matriz del proyecto. Los resultados permiten relacionar cada requisito con una evidencia concreta. El curso determina la calificación. La aplicación se extrajo del commit local `4e16286` de develop y se añadió el [verificador](../scripts/verificar_gate3.py) para la prueba con fichas. La [entrega original con 41 fichas](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/tree/6942299c9ad1f70c51c49c5b7c080f62598ebd9e) se conserva en el historial.

## R1 · Instalación y consulta

Se creó una copia sin entorno, índices, claves ni registros previos. Se instaló `requirements.txt` en un entorno virtual nuevo con Python 3.12 de Windows. Se usaron paquetes de la caché local y la distribución 5.14.0 de pypdfium2 del entorno instalado, reempaquetada para esta prueba. La DLL firmada de ese entorno coincidió por SHA-256 con la del entorno de trabajo. La DLL firmada tiene un tamaño distinto del que figura en el registro original del paquete. No se distribuyen estos binarios. La instalación desde Internet no se ensayó.

`pip check` no encontró dependencias incompatibles. Se copió `.env.example` sin clave y se aportaron los ocho PDF autorizados. El indexador generó 1.281 fragmentos a partir de 695 páginas con texto en 699 páginas físicas.

| Prueba | Resultado observado |
|---|---|
| Uvicorn en 127.0.0.1, puerto 18074 | HTTP 200 en /, /salud, /docs y /corpus. Ocho documentos |
| POST /consultar, cemento gris, solo fuentes, k = 3 | HTTP 200. Guía de construcción p. 19, manual p. 36 y guía de construcción p. 51 |
| Instrucción de anulación | HTTP 400. Los dos intentos dejaron dos líneas JSONL |
| Uvicorn en 18075 con generación simulada | HTTP 200, estado respondida, cita de la página 19. Se ejecutaron recuperación, plantilla y validación de la salida |
| Pruebas de Python en la copia nueva | 89 de 89 con pytest -v |
| Pruebas de interfaz | 10 de 10 con node --test |
| Compilación React con las dependencias existentes | 22 módulos. JavaScript y CSS idénticos por SHA-256 a los de la demostración |

La instalación de npm sin conexión en la copia limpia no encontró Vite 8.4.3 en caché. Se comprobó la compilación con las dependencias instaladas en el proyecto. Para repetir la instalación de React desde cero se requiere acceso al registro de npm o una caché completa. La API y el verificador funcionan sin instalar React.

**Generación real.** La [consulta de Gemini](cierre_gate3_mejorado.md#evidencia-del-servicio-en-el-puerto-8002-y-capítulos-del-video-anterior) proviene del servicio del puerto 8002. El registro del 14 de diciembre a las 17:31:50 UTC contiene 1.967 tokens de entrada, 39 de salida y 1.656,132 ms totales. Se contrastó la respuesta con la tabla 4 de la página 19. Durante esta revisión no se transmitieron otra vez los PDF ni se hizo una llamada nueva al proveedor.

## R6, R7, R8 y R12 · Ensayo independiente sin documentos externos

Desde una copia del proyecto con las dependencias Python instaladas se ejecutó el siguiente comando. Se repitió con la carpeta de PDF ausente. El verificador usa un índice temporal independiente, sin leer el SQLite de los PDF. Los datos de consumo y la salida del modelo de esta prueba son simulados.

```powershell
.\.venv\Scripts\python.exe -m scripts.verificar_gate3
```

| Resultado | Evidencia |
|---|---|
| Índice | 41 fichas, incluidos seis casos ficticios. Primera carga con 41 altas y segunda con cero. Mismos identificadores |
| Cita | CON_declarada.txt, páginas 19 a 20 |
| Solicitudes | 200 en consulta, 400 en intento de anulación y 422 en consulta vacía |
| Observabilidad | Dos registros del servicio RAG. Pydantic rechaza la solicitud vacía antes de entrar al servicio. El modelo simulado recibió una sola llamada |

## R11 · Docker y volumen persistente

Se validaron los archivos de [construcción](../Dockerfile) y [Compose](../compose.yml). La configuración externa usa `.env` y monta los PDF en modo de solo lectura. `docker compose config --quiet` devolvió 0. Los comandos de configuración identificaron el servicio `api` y el volumen `indice_hcp`. La [ejecución anterior de Compose](validacion_etapa_9.md) documenta el arranque y la lectura del volumen desde otro contenedor.

**Inspección directa en Docker Desktop.** Las vistas Containers, Logs, Bind mounts, Stored data y Container in-use mostraron los siguientes datos del despliegue existente.

| Campo | Observación |
|---|---|
| Contenedor e imagen | copiloto-hcp-dev-api-1 · 8d180bd3b3b8 · copiloto-hcp-dev-api:latest |
| Estado y publicación | Running · 8002:8000 |
| Arranque | Application startup complete. Uvicorn en 0.0.0.0:8000. GET /salud con 200 OK |
| Índice de arranque | CON 240, EA3 83, GHG 297, MAN 84, MIN 187, NCH 147, PACT 192, VER 51. Total 1.281 |
| Volumen en uso | copiloto-hcp-dev_indice_hcp, vinculado al mismo contenedor en /app/datos/indice |
| Archivo del volumen | corpus.sqlite, 2,8 MB |
| Montajes del proyecto | datos/pdf en /app/datos/pdf y logs/desarrollo en /app/logs |

La consola denegó el acceso al motor de Docker. Se confirmó el servicio activo y el almacenamiento del índice en un volumen con nombre mediante Docker Desktop. No se ejecutó un nuevo `docker compose up --build` ni una recreación forzada. La aplicación reconstruye SQLite al arrancar. El volumen persistente y la reutilización del índice son propiedades distintas.

**Versión del despliegue.** No se comprobó que la imagen activa incluyera el cambio de búsqueda de categorías `102eb1b`. Entre `c3d31c6` y `4e16286`, el único cambio en la aplicación fue el tratamiento de categorías numeradas en SQLite. No cambiaron Compose, Dockerfile, dependencias, API ni frontend. La consulta de cemento no contiene una categoría numerada. La [prueba de reconstrucción](cierre_gate3_mejorado.md#comprobar-docker-en-windows) permite contrastar una imagen nueva cuando haya acceso al motor.

## R13 · Control de la demostración

La [edición v3](demo_gate3_mejorado_v3.mp4) incluye los comandos y una transcripción identificada del arranque observado en Docker Desktop, capturas de la consulta real, el bloqueo y campos de ambos registros JSONL. Se revisaron los 8.550 fotogramas mediante decodificación completa. El MP4 dura 285 segundos, en 1920 × 1080 a 30 FPS, con 69 subtítulos y audio estéreo. Se decodificó el QR de portada y contraportada. La dirección abre el repositorio público en su rama predeterminada `main`. La revisión se realizó sobre la copia local de `develop` antes de la integración.
