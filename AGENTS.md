# Guía de trabajo del Copiloto HCP

## Prioridad hasta cerrar las mejoras de Gate 3

- Antes de programar, relaciona cada cambio con un requisito R1 a R13 o una actividad concreta de Skillnest. Explica qué se va a comprobar, con qué evidencia y cómo se defenderá en clase. Distingue los requisitos de la rúbrica de las prácticas complementarias del curso.
- Toma como base académica el flujo de Gate 3 de `main`. Mantén `ServicioRAG`, la recuperación con LangChain y Chroma, las fichas del proyecto y los ejemplos simulados. Conserva el orden de validación, recuperación, preparación del prompt y generación con citas. Las pruebas automatizadas usan datos y modelos simulados.
- Evalúa la recuperación según el módulo 2, bloque 27. Para la actividad práctica, selecciona de 8 a 15 preguntas, identifica los fragmentos relevantes por su ID antes de consultar el recuperador real y registra precisión y recall por pregunta y sus promedios. Usa F1 para comparar configuraciones. Guarda fecha, parámetros y resultados de cada ensayo por separado.
- Distingue la calidad de la recuperación de la calidad de las respuestas y de las métricas operativas. Revisa exactitud, completitud, contradicciones y citas. Registra tiempos por etapa, tokens y costo estimado en JSONL (bloque 28 y R12).
- Verifica que README, pruebas, riesgos, diagramas, ejecución con Docker y demostración describan la misma versión. Mantén las importaciones al principio y comenta brevemente en español las dependencias, funciones y clases.
- Conserva la búsqueda SQLite en PDF y su evaluación por página como experimentos de `develop`. Aplaza la priorización por fuente, el glosario bilingüe, la búsqueda híbrida y el reordenamiento avanzado hasta completar la mejora académica.

## Commits en develop

Aplica [Conventional Commits 1.0.0](https://www.conventionalcommits.org/es/v1.0.0/) a los nuevos commits de `develop`. Conserva el historial publicado y la entrega de Gate 3 en `main`.

- Agrupa en cada commit un cambio que se pueda revisar y revertir de forma independiente. Incluye las pruebas necesarias para validar ese cambio.
- Usa `tipo(ámbito): descripción`. El ámbito es opcional. Cuando lo uses, indica el componente afectado, por ejemplo `rag`, `api`, `ui`, `docker` o `git`.
- Escribe el tipo y el ámbito en minúsculas. Redacta la descripción en español y empieza con un verbo en infinitivo.
- Si el cambio rompe la compatibilidad, añade `!` antes de los dos puntos y explica en el cuerpo qué debe adaptar el usuario.
- Antes de confirmar, revisa `git diff --cached`. Excluye credenciales, PDF, índices y registros locales.

| Tipo | Uso | Ejemplo |
| --- | --- | --- |
| `feat` | Nueva funcionalidad | `feat(ui): permitir filtrar por documento` |
| `fix` | Corrección de un error | `fix(api): rechazar preguntas vacías` |
| `docs` | Documentación | `docs(git): documentar la convención de commits` |
| `refactor` | Reorganización sin cambiar el comportamiento | `refactor(rag): simplificar la preparación del contexto` |
| `test` | Pruebas | `test(rag): verificar las páginas citadas` |
| `perf` | Rendimiento | `perf(rag): reducir el tiempo de indexación` |
| `build` | Dependencias o construcción | `build(docker): actualizar la imagen de Python` |
| `style` | Formato del código | `style(api): ordenar las importaciones` |
| `chore` | Mantenimiento | `chore(git): excluir los índices locales` |
