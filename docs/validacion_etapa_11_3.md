# Etapa 11.3 | Evaluación de respuestas con Gemini

**14 de diciembre de 2026 · Windows · [Versión evaluada](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/commit/4e2e03ee69ff6d4c8deeaa1d5d80571b57ac6f03)**

Se completaron seis consultas en español. Las pruebas de cemento y mantención respondieron lo solicitado. Dos respuestas requieren precisiones, una convirtió una recomendación en obligación y el sistema se abstuvo en el caso de alcance 3. Se conserva esta versión como referencia para comprobar las correcciones.

## Método

Se utilizó el [banco HCP v1](banco_hcp_v1.json), con una ejecución por pregunta desde la consola, sin antecedentes. La selección cubre dos documentos en inglés, dos ejemplos sectoriales, una definición con referencias alternativas y una pregunta con recuperación insuficiente. Se compararon las respuestas y citas de la consola con las referencias del banco y los documentos locales. Los tiempos, estados y consumos provienen de las seis entradas de `registro_rag.jsonl` entre las 08:42 y las 08:57 UTC.

Se mantuvieron Chroma, `models/gemini-embedding-001`, `gemini-3.6-flash`, `hcp_pdf_v3` y k = 3. El [ensayo de recuperación](evaluacion_multilingue.md) empleó 20 preguntas con k = 4 y una muestra de 11 casos por fragmento. El 92,50 % de recall por página de ese ensayo mide la recuperación. Estas seis revisiones cualitativas evalúan las respuestas.

## Revisión de exactitud, completitud y citas

Las páginas corresponden a la numeración física del PDF.

| Caso | Resultado | Evidencia y límite observado |
| --- | --- | --- |
| GHG-01 | Correcta con observación | Las páginas 49 y 54 respaldan la regla general para procesos propios o controlados. La nota 2 de la página 61 permite incluir procesos no atribuibles bajo control de la empresa sin disponer de datos primarios. Esa excepción no figura en los pasajes citados. |
| PACT-02 | Requiere corrección | La página 28 excluye el peso del envase de la unidad declarada. La respuesta acierta en ese punto y convierte la recomendación de incluir las emisiones del envase en una obligación. La página 16 define *should* como recomendación. Las páginas 31 y 32 precisan las exclusiones. |
| CON-01 | Aprobada | Las páginas 19 y 31 respaldan una tonelada de cemento gris a la salida de planta, con tipo y contenido de clínker declarados. La guía remite a EN 16908. Conviene indicar que es la unidad recomendada en la guía. |
| MIN-01 | Aprobada | La página 33 respalda una hora-servicio de mantención ejecutada. La tabla 4 presenta el caso como ejemplo de mantención de equipos mineros. |
| NCH-01 | Incompleta | Minería, página 117, y construcción, página 4, sustentan la definición. La norma, página 29, respalda la comparación. Falta explicar que la unidad sirve de referencia para relacionar las entradas y salidas con la función evaluada. |
| EA3-02 | Abstención segura, consulta sin resolver | La aplicación evitó proponer un método sin respaldo y devolvió cero citas. Preguntar por el producto o el punto de entrega resulta ajeno a esta consulta sobre el inventario de la minera. |

### Qué ocurrió en EA3-02

La guía de la industria del cobre, página 31, descarta el método de gasto para la categoría 3 y admite datos específicos del proveedor o datos promedio de la industria. En el ensayo de recuperación previo faltó esa página. La página 27 trata otra categoría. El registro de esta consulta de generación no incluye los identificadores recuperados, por lo que no permite reconstruir su contexto exacto.

El estado registrado fue `aclaracion`. Hubo generación y se contabilizaron 600 tokens de salida. [ServicioRAG](../src/rag_cadena.py) conserva el mensaje predeterminado tanto si recibe `SIN_EVIDENCIA` como si recibe texto sin citas válidas que no sea una pregunta de aclaración aceptada. Por eso la salida acredita la abstención de la aplicación, pero no identifica la causa. Tampoco implica que el documento carezca de respuesta.

## Observabilidad (R12 y bloque 28)

| Caso | Búsqueda (s) | Generación (s) | Total (s) | Tokens entrada | Tokens salida | Chat estimado (USD) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GHG-01 | 1,36 | 3,86 | 5,22 | 1389 | 421 | 0,00262050 |
| PACT-02 | 1,33 | 119,08 | 120,41 | 910 | 600 | 0,00293250 |
| CON-01 | 1,37 | 145,42 | 146,80 | 1484 | 536 | 0,00312300 |
| MIN-01 | 1,36 | 4,65 | 6,00 | 1250 | 579 | 0,00310875 |
| NCH-01 | 1,32 | 170,66 | 171,98 | 1201 | 958 | 0,00449325 |
| EA3-02 | 1,39 | 27,27 | 28,66 | 1410 | 600 | 0,00330750 |

El total incluye la validación y el armado del prompt. Se registraron 7.644 tokens de entrada y 3.694 de salida (11.338 en total). El costo estimado del chat fue de USD 0,01958550 con las tarifas configuradas. Esta cifra excluye los embeddings.

La mediana del tiempo total fue 74,54 s. Tres consultas superaron 120 s. La búsqueda osciló entre 1,32 y 1,39 s. La generación varió entre 3,86 y 170,66 s. Esa etapa agrupa la preparación del cliente, la llamada al modelo y el procesamiento de la salida. Con los datos actuales no se puede atribuir la demora a reintentos, red o procesamiento del proveedor.

## Plan de mejoras y comprobación

| Orden | Cambio acotado | Cómo comprobarlo |
| --- | --- | --- |
| 1. Fidelidad de la respuesta (R4, R8) | Ajustar el prompt para conservar obligaciones, recomendaciones, permisos y ejemplos. Mantener el límite de la evidencia disponible. | Usar fragmentos simulados en pytest. Repetir PACT-02 con Gemini y verificar que recomienda incluir las emisiones del envase. Revisar que GHG-01 conserva el carácter obligatorio de la regla general. |
| 2. Abstención y aclaraciones (R3, R4, R8, R12) | Distinguir una solicitud ambigua, falta de evidencia y citas inválidas. Registrar el motivo sin almacenar la respuesta ni el texto del PDF. Evitar la pregunta genérica sobre entrega cuando no corresponde. | Simular cada salida. Para EA3-02, comprobar que el sistema se abstiene si falta respaldo y responde con los dos métodos si recibe el pasaje pertinente. |
| 3. Latencia (R1, R12, bloque 28) | Medir por separado la creación del cliente y la invocación del modelo. Conservar la latencia total y registrar errores sin exponer credenciales. | Repetir una consulta corta y otra lenta bajo la misma configuración. Comparar tiempo de búsqueda, invocación y total antes de decidir cambios de modelo o límites de espera. |
| 4. Revisión final (R8, R9) | Ejecutar las pruebas simuladas y repetir los seis casos con k = 3 y la nueva versión del prompt. | Comparar cada respuesta, cita, abstención, latencia y consumo con esta tabla. Mantener las referencias originales para que los cambios sean verificables. |

La siguiente iteración mantiene el recuperador y el banco de preguntas. La búsqueda híbrida, la traducción previa y el reordenamiento quedan aplazados.
