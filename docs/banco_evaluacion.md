# Banco de referencia para la etapa 10

**Versión 1.0 · 20 preguntas en español · 8 documentos · 21 referencias de página**

El [banco en JSON](banco_hcp_v1.json) fija las preguntas y las respuestas de referencia antes de medir el buscador. Cada caso tiene un identificador estable, una pregunta, una respuesta esperada en palabras propias y una o más referencias. El campo `fuente` corresponde al identificador del [catálogo v2](catalogo_corpus.json). El campo `pagina_pdf` cuenta desde la primera página del archivo, incluida la portada.

## Cobertura

| Casos | Fuente | Qué se evalúa |
| --- | --- | --- |
| NCH-01 a NCH-04 | NCh-ISO 14067:2019 | Definiciones, comparación de huellas parciales y criterios de corte |
| CON-01 a CON-03 | Construcción | Cemento gris, límites de A1 a A5 y vigencia de las reglas de categoría |
| MIN-01 a MIN-03 | Proveedores mineros | Mantención de equipos, período de los datos y registros de transporte |
| MAN-01 y MAN-02 | Manual de proveedor minero | Datos generales y registro de entradas en la calculadora |
| VER-01 y VER-02 | Verificación HuellaChile | Alcance de un proyecto de reducción y muestreo con aseguramiento razonable |
| EA3-01 y EA3-02 | Alcance 3 de la industria del cobre | Combustible de contratistas y métodos para la categoría 3 del inventario de la minera |
| GHG-01 y GHG-02 | GHG Protocol Product Standard | Datos primarios e indicadores de calidad |
| PACT-01 y PACT-02 | PACT Methodology v3.0 | Límites de la cuna a la puerta y tratamiento del envase |

Las tres preguntas de la interfaz se conservan sin cambios en CON-01, MIN-01 y NCH-01. Las cuatro preguntas de GHG y PACT ponen a prueba la búsqueda en español sobre documentos en inglés. Conviene informar este grupo por separado además del resultado global. Los casos de alcance 3 se refieren al inventario de la empresa compradora. Una respuesta que los trate como la HCP del proveedor cambia el objeto del análisis.

## Cómo leer un caso

En NCH-01, la página 19 define el desempeño que cuantifica la unidad funcional. La 29 explica cómo se relacionan entradas y salidas con esa referencia. Si el sistema solo recupera la segunda página, cubre una de dos referencias. Una respuesta que omite el desempeño queda incompleta aunque cite correctamente la página 29.

Para cotejar cada respuesta se consultó el PDF original. El banco contiene referencias seleccionadas, por lo que una página alternativa puede aportar evidencia válida. Conviene revisar esas alternativas manualmente y registrar los cambios en otra versión del banco antes de volver a comparar resultados.

## Protocolo para la primera medición

1. Mantener fijos el banco, la versión del código, los ocho documentos y el índice. Registrar el entorno, el tamaño de fragmento, el solapamiento y el valor de `k`.
2. Enviar únicamente el campo `pregunta` al buscador, sin antecedentes, pistas de página ni respuestas esperadas. Conservar los cuatro primeros fragmentos en su orden original, antes de cualquier generación. Esta fase funciona sin Gemini.
3. Comparar por pareja `(fuente, pagina_pdf)`. Contar una página de referencia una sola vez por pregunta aunque aparezca en varios fragmentos. Mantener las posiciones originales y no rellenar los lugares repetidos con resultados posteriores.
4. Revisar el contenido de los aciertos. El indicador por página puede sobreestimar el respaldo cuando el fragmento recuperado no contiene el pasaje que responde la pregunta.
5. En una prueba posterior con generación, revisar por separado si la respuesta es correcta, completa, pertinente y respaldada por las citas. Registrar latencia, tokens y costo sin mezclar Windows con Docker ni búsqueda local con generación.

| Indicador por página | Cálculo por pregunta |
| --- | --- |
| Precision@1 | 1 si la primera posición corresponde a una página de referencia y 0 en otro caso. |
| Precision@4 | Páginas de referencia distintas presentes en las primeras cuatro posiciones, dividido por 4. |
| Recall@4 | Páginas de referencia distintas encontradas entre las primeras cuatro, dividido por el total de referencias del caso. |
| Rango recíproco@4 | 1 dividido por la primera posición acertada. Si no hay acierto en las cuatro posiciones, vale 0. |

Promediar cada indicador sobre las 20 preguntas, incluyendo las que no devuelvan resultados. El promedio del rango recíproco es MRR@4.

**Criterio de interpretación.** En 19 casos hay una sola página de referencia. Para ellos, encontrarla en primer lugar da Precision@1 de 100 %, Recall@4 de 100 % y Precision@4 de 25 %. Con esta selección, el máximo promedio de Precision@4 es 21/80 (26,25 %). Para decidir si mejora la recuperación conviene priorizar Recall@4, MRR@4 y la lectura del fragmento. El banco permite comparar versiones sobre estos casos concretos. Consulta los [resultados de la primera medición](validacion_etapa_10_1.md).
