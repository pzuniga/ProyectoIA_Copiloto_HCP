# Continuidad del Copiloto HCP (14 de diciembre de 2026)

Trabajar en la carpeta ProyectoIA_CopilotoHCP de 000_ProyectoIA_Skillnest. La nota CONTEXTO_GATE3.md de la carpeta superior corresponde a la planificación inicial. La implementación ya existe. Conservar la entrega original en main (6942299) y continuar las mejoras en develop (base de código revisada en e0c7e9e).

Leer [las instrucciones](../AGENTS.md), el [README](../README.md) y la [matriz de cierre](cierre_gate3_mejorado.md) antes de modificar código. La matriz contiene el detalle de R1 a R13, el video, los resultados reales y los comandos de Docker.

## Estado del video v2

El [montaje de 4 min 45 s](demo_gate3_mejorado_v2.mp4) incluye el contraste documental, los indicadores R1 a R13 y los extractos de JSONL. La [matriz vigente](revision_obligatorios.md) señala las evidencias parciales. El ensayo más reciente aprobó 89 pruebas Python y 10 de JavaScript.

## Comprobaciones anteriores al ajuste de categorías

- Desde la raíz del repositorio, `.venv\Scripts\python.exe -m pytest -q` aprobó 86 pruebas. Desde frontend, `node --test` aprobó 10. Son pruebas locales sin consultas nuevas a Gemini.
- `docker compose config --quiet` validó la configuración. El motor denegó el acceso a `docker compose ps` y la consulta a /salud en 127.0.0.1, puerto 8002, no conectó desde esta sesión. La disponibilidad previa que documenta la matriz corresponde a otro momento.

## Siguiente sesión

1. **R1, R11 y R13.** Registrar la instalación limpia y grabar el arranque de Docker para completar el video. Comprobar el acceso al motor y el servicio antes de recrear el contenedor. Seguir la matriz para comparar el volumen, el montaje de PDF de solo lectura, los fragmentos y la respuesta sobre cemento antes y después. SQLite se reconstruye al arrancar, por lo que recuperar la página 19 no acredita por sí solo la persistencia.
2. **Bloque 27.** EA3-02 ya recupera la página 31 en SQLite. Queda revisar Chroma y la generación. Separar un fallo de recuperación de una abstención correcta ante pasajes insuficientes. Mantener SQLite y Chroma diferenciados.
3. **R4 y bloque 28.** Revisar la excepción de GHG-01 (p. 61) y la relación entre función, entradas y salidas de NCH-01. Conservar PACT-02 como control. El ensayo previo con Flash-Lite, Chroma, k = 3 y hcp_pdf_v5 produjo ocho respuestas con numeración válida, un rechazo por citas y una abstención. La numeración válida no acredita exactitud ni completitud.

Preservar las evidencias anteriores. Separar pruebas simuladas de ensayos reales y evitar enviar contenido al proveedor sin autorización. No incorporar claves, PDF, índices ni registros locales a Git.

## Ensayo de categorías numeradas (14 de diciembre de 2026)

Para R6 y el bloque 27, SQLite suma a BM25 la frase categoría seguida de su número. Antes descartaba los números cortos. En EA3-02 las cuatro páginas pasaron de 33, 44, 41, 27 a 33, 31, 44, 3. Con k = 3 ya llega al contexto la evidencia sobre el gasto y los dos métodos. Con k = 1 todavía falta.

En las 20 consultas del banco v1, las otras 19 conservaron el orden. Recall@4 pasó de 52,50 % a 57,50 %, precisión@4 de 13,75 % a 15,00 % y precisión@1 se mantuvo en 45 %. Son resultados por página. Para repetir, ejecutar python -m src.evaluacion_rag --motor sqlite. Las 89 pruebas Python pasaron (R8). Sin generación ni nuevas llamadas a Chroma.
