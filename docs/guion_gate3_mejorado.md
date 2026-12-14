# Guion técnico del Copiloto HCP

**Especialización en Inteligencia Artificial para Roles Emergentes · Accenture y Skillnest**

Pablo Zúñiga N. · Gate 3 · Diciembre de 2026 · Rama `develop`

[Video v3](demo_gate3_mejorado_v3.mp4) · [Subtítulos](demo_gate3_mejorado_v3.srt) · [Indicadores por requisito](matriz_evidencias_video.md) · [QR](qr_repositorio.png)

Duración de 4 min 45 s. Narración sintética en español de México, música instrumental original y subtítulos en pantalla. La dirección del QR abre el repositorio en su rama predeterminada, `main`. La revisión de los ocho PDF se preparó en `develop` para su publicación en `main`.

El montaje usa capturas del servicio activo del 14 de diciembre, una reproducción parcial de la tabla de la guía sectorial, diagramas y transcripciones de resultados. Los comandos de Compose se presentan como texto y el video identifica los ensayos anteriores. No se volvió a ejecutar la generación de Gemini durante el montaje.

## 01 · 00:00 a 00:12 · Portada

Portada con el curso, Pablo Zúñiga N., el proyecto y el QR del repositorio.

**00:01** Copiloto de Huella de Carbono de Producto.

**00:04** Pablo Zúñiga presenta el proyecto de la especialización en inteligencia artificial para roles emergentes.


## 02 · 00:12 a 00:30 · El punto de partida

Caso de cemento gris. Selección de la guía HuellaChile para construcción.

**00:12** Una empresa fabrica cemento gris. ¿Debe expresar su huella por saco, por kilo o por tonelada?

**00:19** Antes de hacer cálculos, necesita definir qué cantidad representa al producto y dónde termina el estudio.

**00:26** Vamos a buscar la respuesta en la guía de construcción.


## 03 · 00:30 a 00:58 · Arquitectura

Diagrama progresivo de FastAPI, LangChain, recuperación y generación. Se distinguen SQLite y Chroma.

**00:30** La consulta llega desde la interfaz a FastAPI. Primero se validan los datos y se revisa la pregunta.

**00:37** LangChain organiza la recuperación de evidencia y la generación de la respuesta.

**00:42** La búsqueda local compara palabras. Chroma permite buscar por significado, incluso en otro idioma.

**00:49** La plantilla separa las instrucciones del sistema de la pregunta. Gemini recibe pasajes numerados para citar sus fuentes.


## 04 · 00:58 a 01:23 · Despliegue

Configuración de Compose, transcripción de la puesta en marcha observada en Docker Desktop, volumen activo y reindexación del corpus.

**00:59** Docker Compose configura la aplicación en el puerto ocho mil dos. La clave se mantiene fuera del repositorio.

**01:07** Docker Desktop muestra el servicio activo y su volumen. Allí se guarda el índice de búsqueda.

**01:14** El índice reúne ocho documentos en más de mil fragmentos. Al repetir la carga, el total se mantuvo.


## 05 · 01:23 a 01:43 · Interfaz y API

Pantalla inicial, resultados HTTP de Uvicorn y selección de la tercera pregunta.

**01:24** La pantalla inicial ofrece dos opciones. Podemos buscar en los documentos o pedir una respuesta a Gemini.

**01:31** La API también se puede probar desde Swagger. El servicio de salud permite comprobar que está disponible.

**01:38** Para este ejemplo usamos la tercera pregunta sugerida.


## 06 · 01:43 a 02:18 · Consulta de principio a fin

Consulta local con tres pasajes y generación previa con Gemini 3.5 Flash-Lite. Se identifica la autorización necesaria para transmitir información.

**01:44** Especificamos que fabricamos cemento gris y que el producto sale de la planta.

**01:50** Primero buscamos en los documentos. Sin gastar tokens del modelo, obtenemos tres pasajes.

**01:57** El primer resultado nos lleva a la página diecinueve de la guía de construcción.

**02:03** Al elegir Gemini, enviamos la pregunta y los pasajes seleccionados. Esto requiere autorización para compartir su contenido.

**02:12** La respuesta propone una tonelada de cemento gris a la salida de planta.


## 07 · 02:18 a 02:43 · Verificación documental

Contraste entre la cita y la tabla 4 de la página física 19. Se destaca la fila del cemento gris.

**02:19** ¿Basta con decir una tonelada? Revisemos la cita.

**02:23** La tabla cuatro añade dos condiciones. Debemos declarar el tipo de clínker y su contenido.

**02:30** La guía presenta este caso como ejemplo. Para otro producto hay que revisar la regla de categoría que corresponda.

**02:38** La fuente permite detectar detalles que un resumen podría omitir.


## 08 · 02:43 a 03:05 · Seguridad

Petición bloqueada, HTTP 400 y extracto de la entrada correspondiente en JSONL.

**02:43** Probemos ahora una petición que intenta cambiar las reglas del asistente y revelar sus instrucciones internas.

**02:50** El filtro reconoce el patrón y devuelve un error cuatrocientos, antes de buscar documentos.

**02:56** El registro confirma que no se consumieron tokens. Este control tiene límites y puede dejar pasar otras formulaciones.


## 09 · 03:05 a 03:27 · Observabilidad

Detalles de la consulta de cemento y campos del registro del 14 de diciembre de 2026 a las 17:31:50 UTC.

**03:06** Volvamos a la consulta de cemento. La respuesta tardó alrededor de un segundo y medio.

**03:13** El modelo procesó mil novecientos sesenta y siete tokens de entrada y generó treinta y nueve de salida.

**03:20** Cada consulta deja una línea de registro con la fecha, los tiempos y el costo estimado.


## 10 · 03:27 a 03:57 · Pruebas y evaluación

Pruebas, rutas de documentación, Recall@4 por página y ensayo independiente de diez respuestas.

**03:27** Pasaron ochenta y nueve pruebas en Python y diez de la interfaz. El repositorio incluye los diagramas y las instrucciones de instalación.

**03:36** Con veinte preguntas medimos cuántas páginas de referencia aparecen entre los cuatro primeros resultados.

**03:43** La búsqueda local actual recuperó el cincuenta y siete coma cinco por ciento. Chroma alcanzó el noventa y dos coma cinco en el ensayo anterior.

**03:52** Recuperar la página correcta no garantiza una respuesta correcta.


## 11 · 03:57 a 04:15 · Requisitos obligatorios

Balance de los trece requisitos, con detalle de la instalación, el volumen y la demostración.

**03:58** La revisión interna reúne evidencias de los trece requisitos. Cada indicador señala dónde comprobarlos.

**04:06** En una instalación limpia probamos la consulta local. La respuesta de Gemini y el arranque provienen del servicio desplegado.


## 12 · 04:15 a 04:35 · Próximas mejoras

Hoja de ruta propuesta. Las mejoras se presentan como trabajo futuro.

**04:15** El próximo paso es combinar la búsqueda por palabras y por significado, y comprobar que cada cita respalde la afirmación.

**04:23** Después, el Atlas de factores de emisión podría aportar datos para el cálculo.

**04:29** La memoria por proyecto y las herramientas especializadas completarían esa evolución.


## 13 · 04:35 a 04:45 · Contraportada

Contraportada con agradecimiento, enlace y QR del repositorio.

**04:36** El código QR lleva al repositorio del proyecto. Gracias por acompañarme en esta demostración.
