# Gate 3 · Evidencias del video v2

**Revisión interna de develop: 10 requisitos verificados y 3 parciales.** El dictamen se refiere a la evidencia disponible en esta rama. La evaluación final corresponde al curso.

[Reproducir video](demo_gate3_mejorado_v2.mp4) · [Guion y narración](guion_gate3_mejorado.md) · [Matriz técnica](revision_obligatorios.md) · [Entrega de main](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/tree/main)

La marca de tiempo indica cuándo se activa la tarjeta. La barra conserva el estado hasta comenzar la contraportada. El visto bueno suma un requisito al contador. El círculo ámbar identifica una comprobación parcial.

| Requisito | Tarjeta | Estado | Evidencia y alcance |
|---|---|---|---|
| R1 · Instalación y consulta | [02:13](demo_gate3_mejorado_v2.mp4#t=133) | Parcial | Respuesta real previa con referencia a la página 19. Falta repetir la instalación limpia con ocho PDF externos. [Instalación](../README.md#preparar-los-documentos). |
| R2 · LangChain | [00:38](demo_gate3_mejorado_v2.mp4#t=38) | Verificado | [LangChain](../src/rag_indexer.py) usa el recuperador de Chroma en el modo vectorial. La consulta filmada usa SQLite. |
| R3 · Cadena y RAG | [00:45](demo_gate3_mejorado_v2.mp4#t=45) | Verificado | La [cadena](../src/rag_cadena.py) valida, recupera, arma el contexto y genera con evidencia. |
| R4 · Plantilla y roles | [00:53](demo_gate3_mejorado_v2.mp4#t=53) | Verificado | La [plantilla v5](../src/prompts.py) separa roles. Las [pruebas](../tests/test_rag_cadena.py) cubren la extracción de texto y las citas. |
| R5 · Seguridad | [02:53](demo_gate3_mejorado_v2.mp4#t=173) | Verificado | Bloqueo antes de la búsqueda, HTTP 400 y cero tokens. [Pruebas del filtro](../tests/test_api.py). |
| R6 · Indexación | [01:18](demo_gate3_mejorado_v2.mp4#t=78) | Verificado | Dos cargas de 1.281 fragmentos y consulta local desde 01:50. También se probaron [41 fichas](corpus/), seis simuladas, sin nuevas altas al repetir. |
| R7 · API y Swagger | [01:34](demo_gate3_mejorado_v2.mp4#t=94) | Verificado | FastAPI, Pydantic y Swagger. Se comprobaron [las rutas](../api/main.py) con TestClient. |
| R8 · Pruebas | [03:29](demo_gate3_mejorado_v2.mp4#t=209) | Verificado | 89 pruebas Python y 10 de interfaz aprobadas en esta revisión. [Pruebas](../tests/). |
| R9 · Documentación | [03:33](demo_gate3_mejorado_v2.mp4#t=213) | Verificado | [Instalación](../README.md), [dos diagramas actuales](revision_obligatorios.md#arquitectura-de-develop) y [decisiones](cierre_gate3_mejorado.md). |
| R10 · Credenciales | [01:02](demo_gate3_mejorado_v2.mp4#t=62) | Verificado | Se verificaron la exclusión de [.env](../.gitignore) y la [plantilla sin clave](../.env.example). El análisis de patrones tiene alcance limitado. |
| R11 · Docker y volumen | [01:09](demo_gate3_mejorado_v2.mp4#t=69) | Parcial | [Compose](../compose.yml) válido. Se indica que la [lectura histórica del volumen](validacion_etapa_9.md) corresponde a otra versión. Falta recrear el servicio actual. |
| R12 · Registro JSONL | [03:22](demo_gate3_mejorado_v2.mp4#t=202) | Verificado | Extractos de [registros](../src/metricas.py) y detalles de la consulta. El costo es una estimación de chat. Bloqueo desde 02:57 y consulta desde 03:05. |
| R13 · Demostración | [03:58](demo_gate3_mejorado_v2.mp4#t=238) | Parcial | Duración, enlace, consulta, bloqueo y registro visibles. Se muestra la configuración de Docker. Falta documentar en pantalla el arranque real de esta compilación. |

## Cómo leer los resultados

- **Recuperación.** El [banco](banco_hcp_v1.json) tiene 20 preguntas y 21 referencias. Se promedia la fracción de páginas esperadas recuperadas por pregunta en cuatro posiciones. SQLite obtuvo 52,5 % en la [línea base](validacion_etapa_10_1.md) y 57,5 % después del [ajuste de categorías](continuidad_gate3.md). El 92,5 % corresponde al [ensayo previo de Chroma](evaluacion_multilingue.md).
- **Generación.** En la [serie previa de diez consultas](cierre_gate3_mejorado.md) con tres pasajes hubo ocho salidas con numeración válida, un rechazo por citas y una abstención. La numeración no acredita la fidelidad del contenido.
- **Consulta demostrada.** El ejemplo de cemento en la interfaz usó SQLite con tres pasajes, Gemini 3.5 Flash-Lite y el prompt v5. Duró 1,656 s y consumió 2.006 tokens (1.967 de entrada y 39 de salida), con USD 0,0006876 de chat estimado. El ensayo de recuperación y la serie de diez consultas se analizaron por separado.
- **Alcance.** Los registros originales se conservan fuera de Git. Se transcribieron campos seleccionados del ejemplo y del bloqueo. Los ocho PDF autorizados se aportan localmente. La entrega original mantiene sus fichas y video en main.
