# Etapa 10.1 | Línea base de recuperación documental

> Este ensayo precede al [ajuste de categorías numeradas](continuidad_gate3.md). El 52,50 % de SQLite se conserva como línea base. La nueva medición en el mismo banco dio 57,50 % de Recall@4 por página. El cambio se limitó a EA3-02.

**14 de diciembre de 2026 · [Evaluador 174c295](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/commit/174c2956d50b78dc19555754ed39ac71be925387) · [Banco v1.0](banco_hcp_v1.json)**

De 20 preguntas, 10 recuperaron todas sus páginas de referencia entre los primeros cuatro fragmentos, una recuperó solo parte de la evidencia y nueve quedaron sin coincidencias con las páginas del banco. Estos resultados miden la búsqueda antes de generar una respuesta. Una coincidencia de página puede contener solo parte del pasaje y una página alternativa puede aportar información útil.

## Resultados por idioma de la fuente

Todas las preguntas se formularon en español. La columna de idioma corresponde al documento esperado.

| Idioma | Casos | Precision@1 | Precision@4 | Recall@4 | MRR@4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Global | 20 | 45,00 % | 13,75 % | 52,50 % | 0,4875 |
| Español | 16 | 56,25 % | 17,19 % | 65,62 % | 0,6094 |
| Inglés | 4 | 0,00 % | 0,00 % | 0,00 % | 0,0000 |

Nueve preguntas tuvieron un acierto en la primera posición, una en la segunda y una en la cuarta. El promedio de Recall@4 se obtiene con diez casos completos y medio punto por NCH-01, dividido por veinte. Se encontraron 11 de las 21 referencias. Precision@4 usa 80 posiciones como denominador y su máximo para este banco es 26,25 %. Los [criterios de puntuación](banco_evaluacion.md) conservan las posiciones repetidas y dan un solo acierto por página en cada pregunta.

## Revisión de las 20 preguntas

Se usó la página física del archivo. En la última columna figura la posición del primer fragmento de cada página esperada. Para diagnosticar los fallos se hizo una consulta adicional con la misma pregunta y el mismo orden, ampliando el límite hasta los 1.281 fragmentos del índice. Las posiciones superiores a cuatro no aportan puntos a las métricas.

| Caso | Tema | Página esperada | Posición |
| --- | --- | ---: | ---: |
| NCH-01 | Unidad funcional, definición y aplicación | 19 y 29 | 12 y 1 |
| NCH-02 | Diferencia entre unidad funcional y declarada | 19 | 5 |
| NCH-03 | Comparación de huellas parciales | 29 | 89 |
| NCH-04 | Criterios de corte | 31 | 9 |
| CON-01 | Cemento gris | 19 | 1 |
| CON-02 | Límites de A1 a A5 | 18 | 2 |
| CON-03 | Vigencia de la regla de categoría | 12 | 1 |
| MIN-01 | Mantención de equipos | 33 | 1 |
| MIN-02 | Límite temporal | 34 | 4 |
| MIN-03 | Datos de transporte | 38 | 1 |
| MAN-01 | Producción y metodología | 14 | 1 |
| MAN-02 | Registro de entradas | 16 | 6 |
| VER-01 | Escenario de referencia | 15 | 1 |
| VER-02 | Muestreo | 21 | 1 |
| EA3-01 | Combustible del contratista | 26 | 1 |
| EA3-02 | Métodos para la categoría 3 | 31 | 22 |
| GHG-01 | Datos primarios | 49 | 273 |
| GHG-02 | Indicadores de calidad | 50 | 39 |
| PACT-01 | Límite de la cuna a la puerta | 26 | 262 |
| PACT-02 | Envase | 28 | 398 |

### Qué conviene probar después

- **Definiciones.** La consulta NCH-01 recuperó en primer lugar el uso de la unidad funcional. El pasaje que define el desempeño cuantificado quedó en la posición 12. Conviene medir si dar más peso a los títulos y apartados de definiciones mejora este caso sin perder los aciertos de construcción y minería.
- **Consultas en español sobre fuentes en inglés.** La primera página esperada del grupo apareció en la posición 39 en el mejor caso. Pasar de cuatro a ocho resultados seguiría dejando fuera las cuatro páginas. Una prueba acotada sería ampliar términos técnicos con equivalentes en inglés y medir de nuevo con el banco fijo. Estos cuatro casos no bastan para aislar el efecto del idioma.

## Cómo repetir la evaluación

Se utilizó Windows con Python 3.12.14 y SQLite 3.53.1. El índice local de los ocho PDF del catálogo v2.0 contiene 1.281 fragmentos de hasta 1.700 caracteres, con un solapamiento máximo de 220. El buscador usa FTS5 con BM25. El evaluador trabaja con los primeros cuatro resultados originales y compara el identificador de fuente y la página física.

Con las dependencias instaladas y el índice local preparado según el [README](../README.md), ejecuta en PowerShell desde la raíz de la rama `develop`.

```powershell
.\.venv\Scripts\python.exe -m src.evaluacion_rag
.\.venv\Scripts\python.exe -m pytest -q
```

El comando de evaluación lee el índice de Windows sin modificarlo. No requiere el servidor, Docker ni una clave de Gemini. Muestra las posiciones y reemplaza el informe local `logs/evaluacion_rag.json` (o el directorio configurado en `CARPETA_LOGS`). El informe incluye los identificadores de las preguntas, los pares de fuente y página y las métricas. Omite el texto de los PDF.

Dos ejecuciones consecutivas produjeron informes idénticos. Se revisaron los fragmentos coincidentes y se recalcularon las cuatro métricas a partir de las posiciones. Las 48 pruebas automatizadas pasaron. La calidad de las respuestas generadas, la latencia del modelo y los costos de generación quedan fuera de esta medición.
