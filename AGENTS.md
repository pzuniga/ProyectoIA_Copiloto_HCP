# Guía de trabajo del Copiloto HCP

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
