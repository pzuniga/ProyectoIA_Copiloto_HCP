# Etapa 9 | Validación de Docker en develop

**14 de diciembre de 2026 · [c6abc3f](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/commit/c6abc3fcd148125a45a790a804096c24968cb12d) · Despliegue y lectura del volumen verificados**

Se revisaron las salidas de PowerShell, la respuesta en el navegador y el registro de la consulta. El servicio de desarrollo y la entrega de Gate 3 funcionaron simultáneamente en puertos y volúmenes distintos.

| Entorno | Puerto local | Volumen de Docker | Estado observado |
| --- | ---: | --- | --- |
| Gate 3 | 8001 | `proyectoia_copilotohcp_indice_hcp` | healthy |
| Desarrollo | 8002 | `copiloto-hcp-dev_indice_hcp` | healthy |

## Construcción y arranque

Se usaron Docker 29.10.1, Compose v5.8.1 y la imagen base `python:3.12-slim`. La construcción de `copiloto-hcp-dev-api` tomó 67,9 s y completó `pip check`. El contenedor alcanzó el estado saludable en 16,4 s. El [archivo de Compose](../compose.yml) monta los PDF en modo de solo lectura y separa el índice de los registros.

Para repetir la prueba, prepara los archivos según el [README](../README.md) y libera el puerto 8002 si aún está en uso por Uvicorn local.

```powershell
docker compose config --quiet
docker compose build api
docker compose up -d --no-build --wait --wait-timeout 240 api
docker compose logs --tail 25 api
docker ps
```

| Fuente del catálogo | Páginas con texto / total | Fragmentos |
| --- | ---: | ---: |
| CON | 123 / 123 | 240 |
| EA3 | 53 / 57 | 83 |
| GHG | 148 / 148 | 297 |
| MAN | 57 / 57 | 84 |
| MIN | 119 / 119 | 187 |
| NCH | 68 / 68 | 147 |
| PACT | 98 / 98 | 192 |
| VER | 29 / 29 | 51 |
| **Total** | **695 / 699** | **1.281** |

## Consulta desde el navegador

El servicio devolvió HTTP 200 en `/salud`, `/`, los recursos de la interfaz, `/corpus` y `POST /consultar`. A las 06:55:08 UTC, el ejemplo de cemento gris con Gemini devolvió una tonelada a la salida de planta y citó la página 19 de la guía de construcción.

| Dato de la consulta | Valor |
| --- | ---: |
| Seguridad | 3,630 ms |
| Búsqueda | 12,534 ms |
| Preparación del prompt | 36,682 ms |
| Generación | 3.766,338 ms |
| Tiempo total | 3.819,563 ms |
| Tokens de entrada / salida | 2.187 / 499 |
| Costo estimado | USD 0,0035115 |

El registro de `logs/desarrollo/registro_rag.jsonl` indicó `respondida`, modelo `gemini-3.6-flash`, plantilla `hcp_pdf_v2`, cuatro fragmentos solicitados y cero descartados. La [consulta local de las 06:39 UTC](validacion_etapa_8.md) tardó 40,80 s frente a 3,82 s en Docker. La mayor diferencia se produjo durante la generación. Una comparación aislada no permite atribuir esa diferencia al entorno.

## Lectura del índice desde un segundo contenedor

Con el servicio en marcha, se sustituyó el comando de arranque de un contenedor temporal por una lectura directa de SQLite. Así se evitó ejecutar el indexador en ese contenedor.

```powershell
docker volume ls
@'
import sqlite3  # Comprueba el índice existente sin modificarlo.
from contextlib import closing  # Cierra la conexión al terminar.

ruta = "file:/app/datos/indice/corpus.sqlite?mode=ro"
with closing(sqlite3.connect(ruta, uri=True)) as db:
    print("Integridad", db.execute("PRAGMA integrity_check").fetchone()[0])
    print("Documentos y páginas", db.execute("SELECT COUNT(*), SUM(paginas) FROM fuentes").fetchone())
    print("Fragmentos", db.execute("SELECT COUNT(*) FROM fragmentos").fetchone()[0])
'@ | docker compose run --rm --no-deps -T api python -
```

La comprobación de integridad devolvió `ok`. El lector encontró ocho documentos, 699 páginas y 1.281 fragmentos. Esto confirma que el volumen contiene una base legible desde otro contenedor. El [arranque normal](../Dockerfile) sigue reconstruyendo el índice. Queda pendiente reutilizarlo si los archivos permanecen iguales.
