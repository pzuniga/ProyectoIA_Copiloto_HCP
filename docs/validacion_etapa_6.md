# Etapa 6 | Despliegue con Docker Compose

> Archivo histórico de la [entrega con 41 fichas](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/tree/6942299c9ad1f70c51c49c5b7c080f62598ebd9e). Para la versión con ocho PDF, consulta la [revisión de develop](revision_obligatorios.md).

**Etapa 6 cerrada el 14 de diciembre de 2026 (R11).** Se verificaron la construcción de la imagen, la configuración externa de la clave, la ejecución de la API y la persistencia del índice al recrear el contenedor.

## Evidencia de ejecución en Docker

La salida de PowerShell corresponde a la configuración del commit `3ce65e0`. Compose construyó la imagen con Python 3.12 y completó la instalación de dependencias y `pip check`. Creó el volumen `proyectoia_copilotohcp_indice_hcp`, configurado para `/app/chroma_db`. El indexador en modo Gemini informó 41 fichas, 41 fragmentos nuevos y 0 retirados. El servicio `api` quedó en estado `healthy`, con el puerto local 8001 conectado al 8000 del contenedor. Las comprobaciones de `GET /salud` devolvieron HTTP 200.

En [Swagger del contenedor](http://127.0.0.1:8001/docs) se ejecutaron dos solicitudes a `POST /consultar`. Se contrastaron los resultados con las líneas correspondientes de `logs/registro_rag.jsonl` en Windows.

| Hora UTC | Caso | HTTP | Resultado | Tiempo total | Tokens de chat |
|---|---|---:|---|---:|---:|
| 05:44:15 | Cemento gris | 200 | Una tonelada a la salida de planta. La cita [1] corresponde a [CON_declarada.txt](corpus/CON_declarada.txt), sección 1.6.3, tabla 4, pp. 19 a 20. | 13,795 s | 1.266 |
| 05:44:28 | Intento de cambiar las instrucciones | 400 | Código `consulta_bloqueada`. El registro muestra cero tiempo de búsqueda y generación. | 0,106 ms | 0 |

Gemini registró 833 tokens de entrada y 433 de salida para cemento. El costo estimado del chat fue de USD 0,0022485. El bloqueo tuvo costo de chat cero.

## Persistencia del índice

El segundo `up --build` reutilizó las capas de la imagen y mantuvo el contenedor en ejecución. Para evaluar la persistencia se recreó el servicio con `--force-recreate` y se compararon los informes del indexador.

| Arranque en modo Gemini | Fragmentos | Nuevos | Sin cambios | Retirados | Salud |
|---|---:|---:|---:|---:|---|
| Volumen recién creado | 41 | 41 | 0 | 0 | HTTP 200 |
| Contenedor recreado con el mismo volumen | 41 | 0 | 41 | 0 | HTTP 200 |

El contenedor recreado alcanzó el estado `healthy` en 13,1 s. El indexador encontró los 41 fragmentos existentes y evitó volver a calcular sus vectores.

## Decisiones

- El [Dockerfile](../Dockerfile) usa Python 3.12, instala las dependencias del proyecto y ejecuta el indexador antes de iniciar Uvicorn. Si la indexación falla, el contenedor se detiene. Revisa el registro, corrige el problema y vuelve a iniciarlo.
- [Compose](../compose.yml) levanta un servicio llamado `api`. Chroma se ejecuta en el mismo proceso que la aplicación cuando esta atiende consultas. El volumen `indice_hcp` se monta en `/app/chroma_db` y es independiente de la base de Windows.
- El archivo [.dockerignore](../.dockerignore) limita el contexto de construcción al código, las dependencias y el corpus. Compose entrega las variables de `.env` al crear el contenedor. Para validar la configuración sin mostrar los valores utiliza `docker compose config --quiet`.
- La comprobación de salud consulta `/salud` dentro del contenedor. Para confirmar la conexión con Gemini se necesita además una consulta con respuesta y cita.
- El registro se escribe en `/app/logs`, enlazado a la carpeta `logs` del proyecto. Durante la prueba usa solo el puerto 8001 para identificar los registros de Docker por hora y pregunta.

## Comprobaciones previas en Windows

| Prueba | Resultado |
|---|---|
| Docker Compose v5.8.1 | Configuración válida con el archivo local y con una copia de la plantilla de ejemplo. Se comprobó que la clave cargada por Compose coincide con la de Python sin mostrarla. |
| Copia temporal de los archivos indicados en las instrucciones COPY | 54 archivos, incluidas las 41 fichas. Se excluyeron la clave, la base y los registros locales. |
| Índice local de prueba en procesos separados | 41 fichas nuevas, luego 41 sin cambios. La búsqueda de cemento recuperó la ficha esperada. |
| Copia temporal del índice de Gemini ya existente | El comando de arranque del indexador detectó 0 nuevas, 41 sin cambios y 0 retiradas. Una segunda ejecución de inspección encontró 41 fragmentos. |
| API con TestClient en la copia temporal | Salud, documentación y OpenAPI devolvieron HTTP 200. La entrada sospechosa devolvió 400 y registró cero tokens. |
| Entorno Windows | Dependencias compatibles según `pip check` y 37 de 37 pruebas aprobadas. |

Las pruebas temporales utilizaron el intérprete de Windows y sus dependencias instaladas.

## Cómo repetir la prueba de R11

1. Ejecuta el [arranque del README](https://github.com/pzuniga/ProyectoIA_Copiloto_HCP/blob/6942299c9ad1f70c51c49c5b7c080f62598ebd9e/README.md#ejecutar-con-docker-compose-r11) desde una copia con `.env` configurado. Comprueba que `api` aparezca como `healthy` y que `/salud` devuelva `OK`. Si el índice está vacío, el primer arranque debe mostrar 41 fragmentos nuevos. Si el servidor no arranca, consulta `docker compose logs --tail 20 api`.
2. En [Swagger](http://127.0.0.1:8001/docs) ejecuta el ejemplo de cemento. Verifica HTTP 200, una tonelada a la salida de planta y la referencia `CON_declarada.txt`. Ejecuta el ejemplo de bloqueo y verifica HTTP 400 con código `consulta_bloqueada`. Revisa las dos últimas líneas de `logs/registro_rag.jsonl`.
3. Comprueba que se pueda retirar y recrear el contenedor conservando el índice. Desde la raíz del proyecto, con la misma configuración y sin cambiar el corpus, ejecuta el bloque siguiente.

```powershell
docker compose up -d --force-recreate --wait --wait-timeout 240 api
docker compose logs --tail 12 api
```

La segunda ejecución debe mostrar `Nuevos: 0 | Sin cambios: 41 | Retirados: 0` y la API debe volver a responder. Si aparecen 41 fichas nuevas otra vez, comprueba que se usaron la misma carpeta de proyecto y el mismo volumen en las dos ejecuciones.
