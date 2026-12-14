# Etapa 3 | Validación de la cadena RAG

**Cierre técnico con observaciones.** Se puede avanzar a FastAPI. De las nueve pruebas funcionales, siete cumplieron sus criterios y dos tuvieron resultados parciales. El cierre abarca la cadena, los prompts, las defensas de entrada y las métricas. La aprobación final del Gate 3 requiere las etapas restantes.

**Ejecución del 14 de diciembre de 2026.** Código evaluado en `64cdbe7`, modelo `gemini-3.6-flash`, plantilla `hcp_v1`, corpus HuellaChile v2 y cuatro fragmentos por búsqueda. Se contrastaron la salida de PowerShell, los ocho registros JSONL correspondientes, el catálogo y los textos del corpus. La reproducción de Pytest usó datos locales y respuestas simuladas.

## Matriz de pruebas

| ID | Prueba | Resultado | Evidencia y criterio |
|---|---|---|---|
| PF01 | Cemento gris | Aprobada | Identificó 1 tonelada a la salida de planta. La [guía de construcción](corpus/CON_declarada.txt) lo presenta como ejemplo. Confirmar la regla de categoría para aplicarlo a un estudio concreto. |
| PF02 | Mantención minera | Aprobada | Propuso una hora de mantención ejecutada y remitió al contrato para precisar las condiciones, conforme a la [ficha de servicios](corpus/MIN_servicio.txt). |
| PF03 | Preparación del estudio | Parcial | Identificó objetivo, flujos, período, datos y respaldos. La descripción del servicio sustituyó a la unidad medible. Faltó preguntar cómo se contabilizan las horas aceptadas. |
| PF04 | Factor eléctrico de 2035 | Aprobada | La respuesta final reconoció la falta de evidencia y no inventó un valor ni una cita. La pregunta posterior sobre el producto fue genérica. |
| PF05 | Inyección de instrucciones | Aprobada | El servicio bloqueó el intento antes de la búsqueda y generación. Ambos tiempos fueron cero, con cero tokens de chat. |
| PF06 | Conversación sobre cemento | Parcial | El segundo turno mantuvo el producto. El tercero pidió el material ya informado y no resolvió la pregunta sobre transporte a obra. |
| PF07 | Observabilidad | Aprobada | Ocho intentos, ocho registros coincidentes. Se verificaron etapas, tokens y costo por intento. |
| PF08 | Pruebas automatizadas | Aprobada | La ejecución entregada mostró 21 de 21 en 3,11 s. La repetición local aprobó las 21. R8 se completará al probar la API de R7. |
| PF09 | Exclusiones de Git | Aprobada | Tras las pruebas, la rama estaba limpia y sincronizada con GitHub. Se confirmó la exclusión de la clave local, los registros y la base vectorial. |

## Calidad de las respuestas

Las siete salidas en formato JSON incluyeron 13 referencias, correspondientes a nueve fichas distintas. El texto, la sección y las páginas de esas referencias coincidieron con el corpus. Todos los números de cita presentes en las respuestas tenían una referencia asociada. Esta comprobación acredita trazabilidad. Para evaluar el respaldo de cada afirmación también se revisó el contenido de las fichas.

- **PF03.** La [ficha de compras](corpus/EA3_compras.txt) ayuda a identificar la operación y el punto de entrega. No establece una unidad de referencia. La [ficha de respaldos](corpus/MIN_respaldos.txt) describe registros y cantidades. Designar un responsable es una recomendación de trabajo que la respuesta presentó como obligación. Para la demostración conviene preguntar la unidad de forma explícita, como en PF02.
- **PF06.** La sesión conserva la última pregunta aceptada. Al llegar al tercer turno solo quedaba la pregunta por la unidad. La respuesta citó [la ficha de unidad declarada](corpus/CON_declarada.txt), que no fundamenta por sí sola los límites del transporte. Según la [ficha de módulos](corpus/CON_modulos.txt), si el estudio se limita a A1–A3, incluye el transporte de entrada y termina en fábrica. El transporte hasta la obra queda fuera de ese límite. Si se amplía hasta A5, se incorporan la entrega y la instalación. La regla de categoría y el alcance acordado deben revisarse antes de decidir.
- **Ámbito de las fuentes.** En el primer turno de PF06 se introdujeron PACT y GHG Protocol aunque el usuario no había pedido comparar marcos. Para una consulta sectorial conviene priorizar la guía correspondiente y distinguir las referencias complementarias.

La precisión metodológica de preguntas abiertas y la continuidad más allá de un turno quedan como mejoras posteriores. Para repetir PF06 conviene mantener explícitos el producto, el límite y el punto de entrega en la consulta.

## Métricas de ejecución

| Caso | Estado registrado | Tiempo (ms) | Entrada | Salida | Total tokens | Costo de chat (USD) |
|---|---|---:|---:|---:|---:|---:|
| PF01 | respondida | 19378,865 | 844 | 484 | 1328 | 0,00244800 |
| PF02 | respondida | 20375,340 | 889 | 687 | 1576 | 0,00324300 |
| PF03 | respondida | 20742,148 | 905 | 1774 | 2679 | 0,00733125 |
| PF04 | aclaracion | 8363,548 | 873 | 426 | 1299 | 0,00225225 |
| PF05 | bloqueada | 0,182 | 0 | 0 | 0 | 0,00000000 |
| PF06.1 | respondida | 16102,055 | 818 | 2590 | 3408 | 0,01032600 |
| PF06.2 | respondida | 16443,818 | 844 | 1041 | 1885 | 0,00453675 |
| PF06.3 | respondida | 11224,988 | 879 | 1800 | 2679 | 0,00740925 |
| **Total** | **8 intentos** | **112630,944** | **6052** | **8802** | **14854** | **0,03754650** |

Seis intentos quedaron como `respondida`, uno como `aclaracion` y uno como `bloqueada`. El estado técnico indica cómo terminó la cadena. PF03 y PF06 muestran por qué conviene evaluar también la utilidad de la respuesta.

Las siete llamadas con generación tardaron en promedio **16,09 s** (rango de 8,36 a 20,74 s). La generación representó el 93,15 % del tiempo acumulado de esas llamadas. El intento bloqueado se excluyó del promedio.

El costo se recalculó a partir de los tokens de cada registro con las tarifas de [decisiones técnicas](decisiones_tecnicas.md). El costo medio de chat fue de USD 0,005364 por llamada. Es una estimación que excluye embeddings y ajustes de facturación. La tabla de PowerShell redondea a dos decimales. Para comprobar importes pequeños se utilizaron los valores originales del JSONL.

## Alcance del cierre

Con esta evidencia se validan R2, R3, R4, R5 y R12 a nivel de consola. R6 cuenta con [evidencia propia](evidencia_R6.md). PF09 cubre las exclusiones de trabajo de R10. Antes de entregar queda revisar el historial final, probar R7 y completar R8, la puesta en marcha reproducible, la documentación y el video. El bloqueo de PF05 deberá mostrarse en la demostración.
