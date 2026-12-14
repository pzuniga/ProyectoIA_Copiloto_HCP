# Copiloto HCP | Gate 3 mejorado

14 de diciembre de 2026 · Skillnest · Rama `develop`

El Copiloto permite consultar ocho PDF y contrastar cada afirmación con su página. La [entrega original](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/tree/main) conserva las 41 fichas, las pruebas históricas y el video. Esta revisión separa las evidencias de ambas versiones.

## Decisión y evidencia

En PACT-02 con Chroma, k = 3 y el prompt v4, Flash-Lite citó la página 28 y excluyó correctamente el peso del envase en tres ejecuciones. En las tres convirtió la recomendación de incluir sus emisiones en obligación. La cita permite detectar el error. El control de numeración por sí solo no lo detecta.

| Modelo con v4 | Caso | Segundos totales | Tokens totales | Evaluación |
|---|---|---:|---:|---|
| 3.6 Flash | PACT-02 | 76,72 | 1.838 | Recomendación correcta |
| 3.5 Flash-Lite | PACT-02 | 4,20 / 7,12 / 2,55 | 1.074 / 1.079 / 1.072 | 0 de 3 correctas en modalidad normativa |
| 3.5 Flash-Lite | GHG-01 | 3,44 | 1.510 | Obligación general correcta, excepción sin verificar |

Se eligió Flash-Lite para evaluar si puede conservar su baja latencia con ejemplos contrastados de *shall*, *should* y *may*. Las muestras son pequeñas. Los tres fallos de generación de GHG-01 con 3.6 v4 se excluyen de las comparaciones de respuestas. Dos tuvieron HTTP 503 confirmado. No se atribuye la diferencia de tiempos solo al modelo.

La estimación de chat usa la [tarifa estándar de Google](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.5-flash-lite) consultada el 14 de diciembre de 2026, USD 0,30 de entrada y USD 2,50 de salida por millón de tokens. Excluye embeddings, descuentos y cuotas gratuitas. En el primer PACT-02 de Flash-Lite, 995 tokens de entrada y 79 de salida equivaldrían a USD 0,000496. Los registros históricos no se recalcularon.

## Matriz de comprobación

| Requisitos | Evidencia de develop | Resultado local |
|---|---|---|
| R1, R7 | FastAPI con TestClient, inicio, salud, Swagger y corpus | HTTP 200, modelo Flash-Lite y ocho documentos |
| R2, R3, R6 | [Flujo de recuperación](evaluacion_multilingue.md), LangChain, SQLite y Chroma | Coinciden los 1.281 identificadores. Cemento recupera la página 19 en primera posición con SQLite |
| R4, R8 | [Prompt v5](../src/prompts.py), [pruebas de cadena](../tests/test_rag_cadena.py) y [ensayo](../tests/test_validar_gate3.py) | 76 pruebas aprobadas con cada configuración. Modelos simulados |
| R5, R10 | Bloqueo preventivo y exclusiones de Git | Intento de cambiar instrucciones bloqueado con HTTP 400. Clave, PDF, índices y logs fuera de Git |
| R9 | [README](../README.md), flujo y esta revisión | Comandos y criterios para repetir |
| R11 | Docker Compose en puerto 8002 | Configuración validada. Arranque y persistencia de esta versión pendientes por acceso denegado al motor |
| R12 | [Métricas](../src/metricas.py) y [cadena](../src/rag_cadena.py) | El tiempo de generación incluye cliente e invocación. No sumar dos veces. Un valor nulo representa consumo desconocido |
| R13 | [Video original](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/main/docs/demo_copiloto_hcp.mp4) | Corresponde a main. El guion de abajo permite demostrar los cambios en vivo |

## Evaluación real de v5

Con el entorno de Windows activado y los índices existentes, ejecutar desde la raíz. El comando usa Chroma en su proceso y realiza diez consultas con posible costo. Solo usar documentos autorizados para compartir con Gemini.

```powershell
python -m src.validar_gate3 --gemini
```

Revisar las diez filas de `logs/validacion_gate3_*.jsonl`. Este ensayo guarda respuestas, número de cita, archivo, página y métricas fuera de Git. El registro común conserva solo pregunta y métricas. Un error detiene el ensayo. Los resultados previos se conservan. La sesión reutiliza el cliente, por lo que el primer tiempo y los siguientes pueden diferir. Contrastar el contenido con los PDF antes de aprobar.

| Caso | Criterio de aceptación |
|---|---|
| PACT-02 × 3 | Tres respuestas excluyen el peso y recomiendan incluir emisiones del envase (p. 28) |
| GHG-01 × 3 | Tres respuestas exigen datos primarios para procesos propios o controlados (p. 49). Revisar aparte la excepción de p. 61 |
| CON-01 | Una tonelada de cemento gris a salida de planta como ejemplo (p. 19) |
| MIN-01 | Una hora de servicio de mantención como ejemplo (p. 33) |
| NCH-01 | Referencia cuantificada de la función y relación con entradas y salidas (pp. 19 y 29) |
| EA3-02 | Sin respaldo, abstenerse. Con p. 31, descartar gasto e identificar datos del proveedor y promedios de la industria |

### Resultados reales del 14 de diciembre de 2026

Ejecución de Windows iniciada a las 14:48:15 UTC con Flash-Lite, Chroma, k = 3 y `hcp_pdf_v5`. Las diez consultas finalizaron. El intento anterior se detuvo antes de la generación por un error local de proxy y queda fuera de esta serie.

| Orden | Caso | Estado técnico | Páginas físicas citadas | Total (s) | Tokens | Chat (USD) |
|---|---|---|---|---:|---:|---:|
| 1 | PACT-02 | respondida | 28 | 5,84 | 1220 | 0,0005486 |
| 2 | GHG-01 | respondida | 54, 49 | 5,78 | 1654 | 0,0005798 |
| 3 | PACT-02 | respondida | 28 | 3,13 | 1223 | 0,0005561 |
| 4 | GHG-01 | citas_invalidas | Sin citas | 1,70 | 1657 | 0,0005873 |
| 5 | PACT-02 | respondida | 28 | 1,80 | 1225 | 0,0005611 |
| 6 | GHG-01 | respondida | 49 | 17,40 | 1651 | 0,0005723 |
| 7 | CON-01 | respondida | 19, 31 | 10,38 | 1748 | 0,0006058 |
| 8 | MIN-01 | respondida | 33 | 9,05 | 1513 | 0,0005331 |
| 9 | NCH-01 | respondida | 117, 4, 29 | 20,12 | 1539 | 0,0007059 |
| 10 | EA3-02 | sin_evidencia | Sin citas | 7,66 | 1642 | 0,0005036 |

**Balance.** Ocho respuestas con referencias válidas por número, una abstención y un rechazo por citas. La mediana fue 6,75 s y la suma de tiempos 82,86 s. El chat consumió 15.072 tokens con un costo estándar estimado de USD 0,0057536. En NCH-01, la consulta más lenta, la invocación duró 19,03 s de 20,12 s. Obtener el cliente tardó 32,28 ms en la primera consulta y menos de 0,01 ms en las siguientes.

| Caso | Revisión de contenido |
|---|---|
| PACT-02 | 3/3 correctas. En cada repetición excluyó el peso y recomendó incluir las emisiones. Con v4 se observó 0/3. El alcance de la mejora se limita a esta pregunta. |
| GHG-01 | 2/3 con la regla general y p. 49. Una salida no superó la validación de citas. No se conservó el texto descartado, por lo que no puede determinarse si faltó la cita o su número era inválido. La excepción de p. 61 sigue fuera de las citas. |
| CON-01 | Una tonelada y referencia EN 16908 correctas. Faltó precisar su carácter de ejemplo y declarar tipo y contenido de clínker. |
| MIN-01 | Hora de mantención ejecutada correcta. Conviene explicitar que se trata del ejemplo de la guía. |
| NCH-01 | Definición y comparación pertinentes, pero falta relacionar las entradas y salidas con la función. Páginas 117 de minería, 4 de construcción y 29 de la norma. |
| EA3-02 | Abstención segura. Se eliminó la aclaración irrelevante. La pregunta queda sin resolver y el registro no permite reconstruir todos los pasajes recuperados. |

El criterio de tres respuestas correctas en GHG-01 sigue pendiente. Conservar la validación de citas y registrar los fallos evita presentar una respuesta sin respaldo como resultado aprobado. El número de respuestas con citas no equivale a una tasa de exactitud.

 Caso | Estado técnico | Páginas físicas citadas | Total (s) | Tokens | Chat (USD) |
|---|---|---|---|---:|---:|---:|
| 1 | PACT-02 | respondida | 28 | 5,84 | 1220 | 0,0005486 |
| 2 | GHG-01 | respondida | 54, 49 | 5,78 | 1654 | 0,0005798 |
| 3 | PACT-02 | respondida | 28 | 3,13 | 1223 | 0,0005561 |
| 4 | GHG-01 | citas_invalidas | Sin citas | 1,70 | 1657 | 0,0005873 |
| 5 | PACT-02 | respondida | 28 | 1,80 | 1225 | 0,0005611 |
| 6 | GHG-01 | respondida | 49 | 17,40 | 1651 | 0,0005723 |
| 7 | CON-01 | respondida | 19, 31 | 10,38 | 1748 | 0,0006058 |
| 8 | MIN-01 | respondida | 33 | 9,05 | 1513 | 0,0005331 |
| 9 | NCH-01 | respondida | 117, 4, 29 | 20,12 | 1539 | 0,0007059 |
| 10 | EA3-02 | sin_evidencia | Sin citas | 7,66 | 1642 | 0,0005036 |
