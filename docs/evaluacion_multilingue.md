# Etapa 11 | Recuperación de evidencia en dos idiomas

> Este ensayo precede al [ajuste de categorías numeradas](continuidad_gate3.md). El 52,50 % de SQLite se conserva como línea base. La nueva medición en el mismo banco dio 57,50 % de Recall@4 por página. El cambio se limitó a EA3-02.

> La [prueba de SQLite con glosario](#sqlite-con-glosario-en-develop) corresponde a la versión 0.7.2. Los ensayos de Chroma y la línea base que siguen se conservan como referencias históricas.

La pregunta del experimento es si se recupera mejor la evidencia de GHG Protocol y PACT al representar la consulta en español y los textos originales con el mismo modelo de embeddings. Se mantiene la cadena de LangChain. La traducción, la combinación de buscadores y el reordenamiento quedan para una revisión posterior si las mediciones lo justifican.

## Arquitectura y flujo de consulta

```mermaid
flowchart TD
    P[8 PDF locales] --> I[Índice SQLite por página]
    I -->|Carga explícita con Gemini| C[Chroma en volumen propio]
    U[Interfaz o API] --> S[ServicioRAG valida la pregunta]
    S -->|Bloqueo| B[Error 400]
    S -->|Buscar en PDF| L[Consulta local FTS5]
    S -->|Con Gemini| M{BUSQUEDA_PDF}
    M -->|sqlite| L
    M -->|chroma| V[Embedding de la pregunta en español]
    V --> C
    I --> L
    C --> F[Filtrar fragmentos]
    L --> F
    F -->|Solo fuentes| E[Pasaje y página originales]
    F -->|Generación| G[Prompt delimitado y Gemini]
    G --> R[Respuesta en español y citas]
```

La carga de vectores reutiliza el texto extraído por página con fragmentos de hasta 1.700 caracteres y hasta 220 de solapamiento. El identificador de Chroma depende del contenido y los metadatos. La consola indica cuántos fragmentos coinciden con el índice al empezar. Guarda lotes de 12 para reducir el trabajo que se repite tras una interrupción. Si Gemini responde HTTP 429 con una demora breve o un límite por minuto, espera y reintenta una sola vez ese lote. Si identifica una cuota diaria, una cuota de cero o una espera superior a 90 segundos, se detiene. Consulta los [límites del proyecto en AI Studio](https://aistudio.google.com/rate-limit) antes de reanudar con el mismo comando. La consola omite la respuesta original del proveedor para proteger los datos. El servicio comprueba los identificadores contra SQLite antes de cada búsqueda vectorial. La configuración de desarrollo conserva el índice de fichas de Gate 3 por separado.

## Cómo repetir la medición

Usa el mismo entorno para ambas pruebas. En Windows, con el entorno virtual activo y el índice SQLite preparado, estos comandos funcionan sin clave.

```powershell
python -m pytest -q
python -m src.evaluacion_rag
python -m src.vectores_pdf --local
python -m src.evaluacion_rag --motor prueba
```

El modo de prueba comprueba persistencia y recuperación mediante vectores léxicos simulados. Su resultado carece de valor para decidir si Gemini recupera textos en otro idioma.

**Envío de datos.** El siguiente paso requiere autorización para enviar a Gemini el texto extraído de los ocho PDF, incluida la norma. El filtro del pie de impresión de esta copia limita los datos personales conocidos. Revisa las condiciones de uso de cada documento. La carga y las consultas de embeddings pueden generar costos. Conserva la clave en el archivo local `.env`.

```powershell
python -m src.vectores_pdf --gemini
if ($LASTEXITCODE -eq 0) { python -m src.evaluacion_rag --motor chroma }
```

Como alternativa, para evaluar solo dentro del volumen de Docker, usa los siguientes comandos en la raíz de `develop`. La primera línea actualiza la imagen. El arranque solo prepara SQLite.

```powershell
docker compose up -d --build --wait --wait-timeout 240 api
docker compose exec api python -m src.evaluacion_rag
docker compose exec api python -m src.vectores_pdf --gemini
if ($LASTEXITCODE -eq 0) { docker compose exec api python -m src.evaluacion_rag --motor chroma }
```

La evaluación usa la pregunta original y obtiene los primeros cuatro fragmentos una sola vez por pregunta. Con Chroma real se generan embeddings para 20 consultas. La generación de respuestas se prueba aparte. Cada ensayo conserva fecha UTC, motor, modelo cuando corresponde, parámetros, versiones, IDs y resultados en un JSON independiente de `logs` (en Docker, `logs/desarrollo`). El informe omite el contenido de los documentos.

## Cómo interpretar los resultados

**Por página.** Las [20 preguntas originales](banco_hcp_v1.json) permiten comparar la [línea base de SQLite](validacion_etapa_10_1.md) con Chroma. En Windows se reprodujo un Recall@4 de 52,50 % global, 65,62 % para fuentes en español y 0 % para las cuatro preguntas con fuentes en inglés. Revisar también la posición del primer acierto (MRR@4 global de 0,4875) y cada pasaje en inglés. Una pregunta de este grupo equivale a 25 puntos porcentuales.

**Por fragmento (módulo 2, bloque 27).** Se eligieron 11 casos del mismo banco, con los ocho documentos y las cuatro preguntas sobre fuentes en inglés. Los [12 ID de referencia](../src/evaluacion_fragmentos.py) se fijaron leyendo los pasajes antes del ensayo vectorial. Por ejemplo, `CON:19:2` indica construcción, página física 19, segundo fragmento. Si cambia la división o la edición de los PDF hay que revisar las etiquetas. En EA3-01 la búsqueda local recuperó la página 26, pero devolvió la parte 1. La parte 2 contiene la distinción según quién compra el combustible.

Se calcula la precisión dividiendo los aciertos únicos por k, el recall dividiéndolos por el número de referencias y F1 como la media armónica de ambos (cero si faltan aciertos). Se promedian los resultados por pregunta, incluidos los ceros. Se toman cortes del mismo listado ordenado.

| SQLite en Windows, 11 casos | Precisión | Recall | F1 |
| --- | ---: | ---: | ---: |
| k = 1 | 36,36 % | 31,82 % | 33,33 % |
| k = 2 | 18,18 % | 31,82 % | 22,73 % |
| k = 4 | 9,09 % | 31,82 % | 13,94 % |

La muestra tiene una referencia por pregunta salvo NCH-01, que exige dos. Esta selección favorece cortes pequeños en F1. El ensayo principal conserva k = 4 para comparar ambos motores.

## Etapa 11.2 | Resultados con embeddings reales

El 14 de diciembre de 2026 se compararon los informes de SQLite (07:47 UTC) y Chroma (08:37 UTC) sobre el banco v1.0 y el catálogo v2.0. Ambos usaron Windows, Python 3.12.14 y los mismos 1.281 fragmentos. Chroma usó `models/gemini-embedding-001` y búsqueda por similitud. Las 20 consultas originales se enviaron en español, sin traducción previa. La medición termina antes de generar respuestas.

| Resultados por página | Precisión@1 | Precisión@4 | Recall@4 | MRR@4 |
| --- | ---: | ---: | ---: | ---: |
| SQLite, 20 casos | 45,00 % | 13,75 % | 52,50 % | 0,4875 |
| Chroma, 20 casos | 55,00 % | 23,75 % | 92,50 % | 0,7250 |
| Chroma, 16 casos con fuentes en español | 56,25 % | 23,44 % | 90,62 % | 0,7292 |
| Chroma, 4 casos con fuentes en inglés | 50,00 % | 25,00 % | 100,00 % | 0,7083 |

Chroma recuperó todas las páginas de referencia en 18 preguntas, parte de ellas en una y ninguna en otra. El recall promedio fue (18 + 0,5) / 20 = 92,50 %. Sumó ocho casos completos frente a SQLite y mantuvo las páginas que SQLite encontraba entre los cuatro primeros resultados. La primera página pertinente bajó una posición en NCH-01, CON-02 y MIN-01. El máximo posible de precisión@4 por página en este banco es 21/80 = 26,25 %.

| Chroma por fragmento, 11 casos | Precisión | Recall | F1 promedio |
| --- | ---: | ---: | ---: |
| k = 1 | 45,45 % | 45,45 % | 45,45 % |
| k = 2 | 40,91 % | 81,82 % | 54,55 % |
| k = 3 (análisis posterior) | 30,30 % | 90,91 % | 45,45 % |
| k = 4 | 22,73 % | 90,91 % | 36,36 % |

**Cómo elegir k.** Dos fragmentos obtienen el mejor F1. Con tres se recupera también la evidencia de GHG-01 sobre datos primarios. La cuarta posición no aporta referencias nuevas en este ensayo. Para probar la generación se propone k = 3, con un máximo de tres pasajes por consulta. El corte adicional se calculó sobre las tres primeras posiciones guardadas en los informes con k = 4. Conviene verificar la consulta directa con k = 3 antes de modificar la configuración.

### Revisión de los pasajes

| Caso | Evidencia observada | Interpretación |
| --- | --- | --- |
| GHG-01 | `GHG:49:1`, posición 3 | Distingue los procesos que la empresa posee o controla al pedir datos primarios. |
| GHG-02 | `GHG:50:1`, posición 2 | Contiene los cinco indicadores de calidad de datos. |
| PACT-01 | `PACT:26:1`, posición 1 | Delimita el transporte aguas arriba, el uso y el fin de vida. |
| PACT-02 | `PACT:28:2`, posición 1 | Distingue el peso del envase de las emisiones asociadas al envase. |
| EA3-01 | `EA3:26:2`, posición 2 | Recupera la distinción según quién adquiere el combustible. |
| NCH-01 | `NCH:29:2`, posición 2 | Coincide la página, pero faltan los dos fragmentos normativos de referencia. MIN:117:2 y CON:4:1 sí aportan definiciones alternativas. |
| EA3-02 | Falta `EA3:31` | La página 27 trata la categoría 1. Aplicar su método de gasto a la categoría 3 sería incorrecto. Comprobar si el sistema reconoce la falta de evidencia. |

Los cuatro aciertos en fuentes en inglés corresponden a dos documentos. Ese resultado no permite generalizar a otras consultas. Se mantienen las etiquetas originales para que el resultado sea comparable. La [etapa 11.3](validacion_etapa_11_3.md) revisa seis respuestas en español y sus citas con k = 3. Se conserva SQLite para la búsqueda local y se propone Chroma para el modo con Gemini.

## Evidencia para Gate 3

- **R2, R3, R4 y R6.** Mostrar la cadena, el recuperador de LangChain y la cita con página. Repetir la indexación y verificar cero altas con el mismo corpus. La comparación de métricas complementa la rúbrica.
- **R5 y R8.** Ejecutar las pruebas con modelos simulados. Demostrar que la validación bloquea la consulta antes de solicitar el vector de la pregunta.
- **R9 y R11.** Contrastar el flujo anterior con las instrucciones del README y verificar que el índice persiste en el volumen de desarrollo.
- **R12 y bloque 28.** Revisar el motor y los tiempos por etapa en `registro_rag.jsonl`. Los tokens y el costo estimado corresponden al chat. La latencia de búsqueda incluye el embedding cuando se usa Chroma. El costo de embeddings queda fuera de esa estimación.
- **Revisión de respuesta.** Tras habilitar Chroma según el README, probar una pregunta de PACT y otra de GHG. Contrastar exactitud, completitud, contradicciones y citas frente al banco y al pasaje original. Exigir la explicación en español. Repetir con cemento y mantención para comprobar que se conservan los ejemplos anteriores. El video original de R13 y las evidencias históricas de Gate 3 corresponden a la [entrega 6942299](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/tree/6942299c9ad1f70c51c49c5b7c080f62598ebd9e).

## SQLite con glosario en develop

El 14 de diciembre de 2026 (Santiago) se repitió el [banco v1.0](banco_hcp_v1.json) sobre el catálogo v2.0 con los mismos ocho PDF y 1.281 fragmentos. Se contrastó el commit `3ddb49e` con la versión 0.7.2 en Windows. El objetivo fue comprobar la recuperación (R3 y R6) con tres pasajes en React y comparar cuatro posiciones con el ensayo anterior del bloque 27.

En la versión anterior, la pregunta sobre los indicadores de GHG Protocol recuperó las páginas 8, 7 y 6. La de PACT recuperó minería 25, construcción 61 y minería 36. El resultado se repitió al final de una conversación con otros temas. El nombre del modelo de chat por sí solo no identifica al buscador.

El [glosario](../src/glosario_pdf.py) reconoce términos como «datos primarios» o «transporte aguas arriba» y busca sus equivalentes en la fuente inglesa nombrada. Se usa SQLite FTS5 con BM25 y un filtro por documento. Si faltan coincidencias o una fuente inequívoca, se mantiene la búsqueda general. El glosario tiene cobertura limitada. Las preguntas con varias fuentes o terminología distinta pueden necesitar revisión. La ruta de Chroma sigue usando embeddings.

| Indicador de recuperación | SQLite anterior | SQLite con glosario |
|---|---:|---:|
| Recall@4 por página, 20 preguntas | 57,50 % | 77,50 % |
| Recall@4 por página, 16 de fuentes en español | 71,88 % | 71,88 % |
| Recall@4 por página, 4 de fuentes en inglés | 0 % | 100 % |
| Precisión@1 por página, 20 preguntas | 45 % | 60 % |
| F1@4 por fragmento, 11 preguntas | 13,94 % | 28,48 % |

Las 16 consultas con fuentes en español conservaron el orden de los cuatro resultados. Las cuatro consultas sobre documentos en inglés se usaron para ajustar y comprobar la búsqueda. El resultado es una prueba de regresión sobre esos ejemplos, sin estimar la tasa de acierto en otras preguntas.

| Caso del banco | Fragmento de referencia | Posición con tres pasajes |
|---|---|---:|
| GHG-01, datos primarios | GHG:49:1 | 1 |
| GHG-02, indicadores de calidad | GHG:50:1 | 2 |
| PACT-01, cuna a la puerta | PACT:26:1 | 1 |
| PACT-02, envase | PACT:28:2 | 1 |

### Comprobación de la aplicación

1. Con el índice de PDF preparado, ejecuta `python -m src.evaluacion_rag --motor sqlite`. El informe identifica la búsqueda con `bm25_glosario_v1` y registra métricas para uno, dos, tres y cuatro fragmentos. Los informes de ensayos quedan en registros locales separados.
2. Para probar con Docker, reconstruye el servicio desde la raíz con `docker compose up -d --build --wait api` y comprueba que [Swagger](http://127.0.0.1:8002/docs) indique 0.7.2. Abre [la aplicación](http://127.0.0.1:8002/) y presiona Ctrl+F5.
3. Selecciona **Buscar en PDF**. Pregunta «¿Cuáles son los cinco indicadores de calidad de datos del GHG Protocol Product Standard?» y «Según PACT v3.0, ¿el límite de la cuna a la puerta incluye el transporte aguas arriba, el uso y el fin de vida del producto?». Revisa las páginas 50 y 26 de los respectivos PDF. En **Detalles de la consulta**, comprueba el motor SQLite y la fuente del glosario (R12).
4. Para reproducir el historial, sigue con CON-01 y MIN-03 y repite GHG-02 y PACT-01. En la API local se comprobó la entrada al modelo con cero a cinco intercambios previos. Se usaron los PDF reales y se simuló la generación. Las [pruebas automatizadas](../tests/test_pdf.py) usan documentos ficticios y verifican también los cambios de fuente.
5. Para evaluar la redacción (R4), usa **Con Gemini** con SQLite y contrasta cada afirmación con la cita. Esto consume tokens. La prueba local no evaluó respuestas nuevas de Gemini ni verificó el contenedor reconstruido.
