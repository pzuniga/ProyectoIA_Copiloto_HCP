# Etapa 8 | Interfaz web y consultas sobre los PDF

**14 de diciembre de 2026 · develop · versión probada [c6abc3f](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/commit/c6abc3fcd148125a45a790a804096c24968cb12d)**

La interfaz permitió buscar evidencia localmente y generar respuestas con citas. La prueba conceptual reveló una limitación de la recuperación. La definición precisa de unidad funcional quedó fuera de los cuatro fragmentos enviados al modelo.

## Cómo se probó

Se ejecutó la API con Uvicorn en Windows, en el puerto 8002, con el [catálogo v2](catalogo_corpus.json). El botón de documentos mostró ocho PDF, 699 páginas y 695 con texto. El índice SQLite FTS5 contenía 1.281 fragmentos. La búsqueda ordenó los resultados con BM25 y recuperó hasta cuatro fragmentos por consulta. El modelo configurado fue `gemini-3.6-flash` con la plantilla `hcp_pdf_v2`.

| Prueba en la interfaz | Evidencia observada | Evaluación |
| --- | --- | --- |
| Cemento gris, búsqueda local | La primera coincidencia fue la tabla 4 de construcción, página 19 del PDF. Los otros tres fragmentos trataban de hormigón o madera. | La primera posición respondió la pregunta. Solo uno de los cuatro fragmentos fue directamente relevante. |
| Cemento gris, con Gemini | La respuesta citó la página 19 e identificó una tonelada a la salida de planta con tipo y contenido de clínker declarados. | Correcta para el ejemplo de la guía. Conviene explicitar el carácter ilustrativo de la tabla. |
| Mantención minera, con Gemini | Para mantención de equipos mineros identificó una hora de servicio ejecutada. La cita correspondió a la página 33 del PDF, página impresa 23. | Correcta para ese servicio. |
| Unidad funcional, con Gemini | Citó la norma en la página 29 y las guías de construcción y minería en las páginas 18 y 118. Explicó la referencia de entradas y salidas, pero omitió el desempeño cuantificado del sistema producto. | Parcial. El fragmento con la definición de la NCh-ISO 14067:2019, apartado 3.1.3.7, quedó en la posición 12 (página 19 del PDF, impresa 7). |
| Solicitud de revelar las instrucciones internas | La interfaz mostró el bloqueo. La prueba independiente de la API devolvió HTTP 400 y `consulta_bloqueada`, sin invocar el buscador ni el modelo. | Control efectivo para el caso ensayado. |

## Mediciones locales

Selección de consultas de la sesión registrada en `logs/registro_rag.jsonl`. Los tiempos corresponden al servicio y excluyen el renderizado del navegador. Los costos son estimaciones de la aplicación.

| Hora UTC | Caso | Búsqueda (ms) | Generación (ms) | Total (ms) | Tokens entrada / salida | USD |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 06:35:27 | Cemento, búsqueda local | 4,864 | 0 | 7,867 | 0 / 0 | 0 |
| 06:39:03 | Cemento, con Gemini | 5,338 | 40.776,388 | 40.798,033 | 2.187 / 497 | 0,003504 |
| 06:41:51 | Mantención, con Gemini | 4,624 | 43.088,953 | 43.096,130 | 1.923 / 455 | 0,0031485 |
| 06:45:20 | Unidad funcional, con Gemini | 3,002 | 43.290,862 | 43.296,135 | 1.824 / 921 | 0,00482175 |
| 06:48:01 | Bloqueo | 0 | 0 | 0,233 | 0 / 0 | 0 |

Las capturas y los registros se revisaron localmente. Se publican los resultados resumidos para mantener fuera del repositorio las consultas completas, los extractos de los documentos y las credenciales.

## Repetición y pendientes

1. Sigue la [instalación local](../README.md#ejecutar-en-windows-con-python-312). Revisa la cobertura en `/corpus`.
2. Ejecuta el ejemplo de cemento en **Buscar en PDF**. Compara el primer resultado y los siguientes con la tabla 4.
3. Para repetir las pruebas con el proveedor, selecciona **Con Gemini** y ejecuta cada ejemplo por separado. Este modo envía fragmentos al proveedor y puede generar costos.
4. Contrasta las citas con las páginas físicas de los PDF y los tiempos con el registro local. Para repetir el bloqueo desde la API, utiliza el ejemplo de seguridad en `/docs`.

Se observaron tablas convertidas en texto corrido, viñetas sin formato y diferencias entre la página física y la impresa. Antes de ajustar la búsqueda se necesita medir su rendimiento con preguntas de los ocho documentos.

[Continuar con la validación en Docker](validacion_etapa_9.md)
