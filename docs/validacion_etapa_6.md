# Etapa 6 | Despliegue con Docker Compose

**Estado al 14 de diciembre de 2026.** Configuración validada. El cierre de R11 requiere ejecutar la imagen y verificar la persistencia del volumen con Docker. La consola de trabajo recibió un error de permisos al conectarse al motor Linux.

## Decisiones

- El [Dockerfile](../Dockerfile) usa Python 3.12, instala las dependencias del proyecto y ejecuta el indexador antes de iniciar Uvicorn. Si la indexación falla, el contenedor se detiene. Revisa el registro, corrige el problema y vuelve a iniciarlo.
- [Compose](../compose.yml) levanta un servicio llamado `api`. Chroma se ejecuta en el mismo proceso que la aplicación cuando esta atiende consultas. El volumen `indice_hcp` se monta en `/app/chroma_db` y es independiente de la base de Windows.
- El archivo [.dockerignore](../.dockerignore) limita el contexto de construcción al código, las dependencias y el corpus. Compose entrega las variables de `.env` al crear el contenedor. Para validar la configuración sin mostrar los valores utiliza `docker compose config --quiet`.
- La comprobación de salud consulta `/salud` dentro del contenedor. Para confirmar la conexión con Gemini se necesita además una consulta con respuesta y cita.
- El registro se escribe en `/app/logs`, enlazado a la carpeta `logs` del proyecto. Durante la prueba usa solo el puerto 8001 para identificar los registros de Docker por hora y pregunta.

## Comprobaciones efectuadas

| Prueba | Resultado |
|---|---|
| Docker Compose v5.8.1 | Configuración válida con el archivo local y con una copia de la plantilla de ejemplo. Se comprobó que la clave cargada por Compose coincide con la de Python sin mostrarla. |
| Copia temporal de los archivos indicados en las instrucciones COPY | 54 archivos, incluidas las 41 fichas. Se excluyeron la clave, la base y los registros locales. |
| Índice local de prueba en procesos separados | 41 fichas nuevas, luego 41 sin cambios. La búsqueda de cemento recuperó la ficha esperada. |
| Copia temporal del índice de Gemini ya existente | El comando de arranque del indexador detectó 0 nuevas, 41 sin cambios y 0 retiradas. Una segunda ejecución de inspección encontró 41 fragmentos. |
| API con TestClient en la copia temporal | Salud, documentación y OpenAPI devolvieron HTTP 200. La entrada sospechosa devolvió 400 y registró cero tokens. |
| Entorno Windows | Dependencias compatibles según `pip check` y 37 de 37 pruebas aprobadas. |

Las pruebas temporales utilizaron el intérprete de Windows y sus dependencias instaladas. La construcción de la imagen Linux y la ejecución del contenedor se verifican por separado.

## Prueba de cierre de R11

1. Ejecuta el [arranque del README](../README.md#ejecutar-con-docker-compose-r11) desde una copia con `.env` configurado. Comprueba que `api` aparezca como `healthy` y que `/salud` devuelva `OK`. Si el índice está vacío, el primer arranque debe mostrar 41 fragmentos nuevos. Si el servidor no arranca, consulta `docker compose logs --tail 20 api`.
2. En [Swagger](http://127.0.0.1:8001/docs) ejecuta el ejemplo de cemento. Verifica HTTP 200, una tonelada a la salida de planta y la referencia `CON_declarada.txt`. Ejecuta el ejemplo de bloqueo y verifica HTTP 400 con código `consulta_bloqueada`. Revisa las dos últimas líneas de `logs/registro_rag.jsonl`.
3. Comprueba que se pueda retirar y recrear el contenedor conservando el índice. Desde la raíz del proyecto, con la misma configuración y sin cambiar el corpus, ejecuta el bloque siguiente.

```powershell
docker compose down
docker compose up -d --wait --wait-timeout 240
docker compose ps
docker compose logs --tail 12 api
Invoke-RestMethod -Uri 'http://127.0.0.1:8001/salud'
```

La segunda ejecución debe mostrar `Nuevos: 0 | Sin cambios: 41 | Retirados: 0` y la API debe volver a responder. Si aparecen 41 fichas nuevas otra vez, comprueba que se usaron la misma carpeta de proyecto y el mismo volumen en las dos ejecuciones.
