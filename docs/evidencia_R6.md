# Evidencia R6 | Índice de HuellaChile v2

## Verificación con Gemini

Se indexaron 41 fichas en Chroma (35 síntesis de ocho documentos y seis casos simulados). La inspección del índice persistente confirmó 41 identificadores únicos, 41 vectores de 3.072 dimensiones y la coincidencia de los textos y metadatos con el corpus. La segunda ejecución utilizó el mismo directorio y el mismo comando que la primera.

| Ejecución de `python -m src.rag_indexer` | Nuevos | Sin cambios | Retirados |
|---|---:|---:|---:|
| Carga inicial en PowerShell | 41 | 0 | 0 |
| Repetición sobre la colección guardada | 0 | 41 | 0 |

### Búsqueda de fragmentos

Estos son los encabezados de los cuatro fragmentos recuperados en cada búsqueda de la consola. Se incluye un extracto del primer resultado para comprobar su pertinencia.

```text
python -m src.rag_indexer --buscar "¿Qué unidad declarada corresponde al cemento gris a la salida de planta?"
[1] CON_declarada.txt | PDF 19-20
[2] MIN_unidad.txt | PDF 30-31
[3] PACT_envase.txt | PDF 27-28
[4] CON_unidad.txt | PDF 18-20
```

**Cemento gris.** La primera ficha identifica «1 tonelada de cemento gris a la salida de planta».

```text
python -m src.rag_indexer --buscar "¿Qué unidad declarada se usa para el servicio de mantención en minería?"
[1] MIN_servicio.txt | PDF 30-33
[2] MIN_unidad.txt | PDF 30-31
[3] EA3_mantencion.txt | PDF 26
[4] MAN_generales.txt | PDF 13-14
```

**Mantención minera.** La primera ficha identifica «una hora de mantención ejecutada». La definición del servicio depende del contrato.

La ficha esperada ocupó el primer lugar en las dos consultas. Para cemento también aparecieron una ficha de insumos mineros y otra de envases. En la generación de respuestas conviene priorizar la guía del sector consultado y citar únicamente los fragmentos que sustentan la respuesta.

Los dos ejemplos comprueban la recuperación documental. La [evaluación de la etapa 5](validacion_etapa_5.md) incluye la revisión de las respuestas del modelo de chat. En la ejecución de `pytest -v` de la etapa 2 se aprobaron las seis pruebas en 2,56 s. Esas pruebas usan datos locales y se ejecutan independientemente de las búsquedas con Gemini.

## Prueba local sin conexión

Prueba con Chroma en un directorio temporal vacío. Cada comando se ejecutó en un proceso de Python distinto. El modo local compara palabras compartidas y no utiliza Gemini. Los nombres de archivo y los fragmentos provienen del índice recuperado.

Se verificó la coincidencia de las 41 fichas y el catálogo con el ZIP de origen. La colección de trabajo y la de prueba contienen los mismos 41 identificadores.

## Primera indexación

```text
python -m src.rag_indexer --local
Modo local de prueba (coincidencia de palabras)
Fichas: 41 | Fragmentos: 41
Nuevos: 41 | Sin cambios: 0 | Retirados: 0
```

## Reindexación sin cambios

```text
python -m src.rag_indexer --local
Modo local de prueba (coincidencia de palabras)
Fichas: 41 | Fragmentos: 41
Nuevos: 0 | Sin cambios: 41 | Retirados: 0
```

## Inventario

```text
python -m src.rag_indexer --local --inspeccionar
Modo local de prueba (coincidencia de palabras)
Fragmentos almacenados: 41
CON_declarada.txt | Unidad declarada de materiales para HuellaChile
CON_modulos.txt | Módulos A1 a A3 y extensión hasta A5
CON_reglas.txt | Reglas de categoría de producto en construcción
CON_unidad.txt | Cantidad comercial y desempeño en obra
EA3_compras.txt | Compras de bienes y servicios para una empresa del cobre
EA3_mantencion.txt | Mantención por terceros en faena y combustible aportado por el cliente
EA3_maquila.txt | Maquila de cobre como servicio de transformación
EA3_proveedor.txt | Datos específicos del proveedor y método híbrido
EA3_tramos.txt | Conciliación de tramos de transporte del cobre
EA3_transporte.txt | Flete y distribución en las categorías 4 y 9 del cliente
GHG_datos.txt | Revisión de datos del inventario
GHG_frontera.txt | Alcance para un producto final
GHG_mapa.txt | Mapa de procesos del ciclo de vida
GHG_producto.txt | Producto final o intermedio y unidad de análisis
MAN_entradas.txt | Caracterización de procesos en HuellaChile
MAN_generales.txt | Datos generales de HuellaChile
MIN_cliente.txt | Solicitud de HCP de un cliente minero para su alcance 3
MIN_entrega.txt | HuellaChile para minería y punto de entrega
MIN_periodo.txt | Período representativo del producto o servicio
MIN_procesos.txt | Procesos unitarios, producto principal, intermedios y coproductos
MIN_producto.txt | Objetivo y alcance geográfico del suministro minero
MIN_respaldos.txt | Plan de levantamiento de datos para bienes y servicios
MIN_responsables.txt | Responsables de datos en una empresa chilena proveedora de minería
MIN_servicio.txt | Unidad declarada de servicios prestados a la minería en Chile
MIN_unidad.txt | Unidad declarada para insumos mineros
NCH_alcance.txt | Descripción del alcance
NCH_calidad.txt | Calidad de los datos de actividad
NCH_corte.txt | Límites del sistema y criterios de corte
NCH_objetivo.txt | Objetivo de un estudio de HCP
NCH_unidad.txt | Unidad funcional, unidad declarada y flujo de referencia
PACT_envase.txt | Unidad declarada y envase
PACT_limites.txt | Intercambio de huellas de la cuna a la puerta
PACT_proveedores.txt | Datos primarios y secundarios de proveedores
SIM_alimentacion.txt | Caso simulado | Alimentación en Atacama
SIM_cal.txt | Caso simulado | Cal viva para minería
SIM_cemento.txt | Caso simulado | Cemento para construcción
SIM_jugo.txt | Caso simulado | Jugo de manzana
SIM_mantencion.txt | Caso simulado | Mantención en Antofagasta
SIM_servicio.txt | Caso simulado | Lavandería en Valparaíso
VER_alcance.txt | Alcance de la verificación y materialidad
VER_respaldo.txt | Trazabilidad y respaldo documental
```

## Cemento gris

```text
python -m src.rag_indexer --local --buscar "¿Qué unidad declarada corresponde al cemento gris a la salida de planta?"
Modo local de prueba (coincidencia de palabras)

[1] CON_declarada.txt | PDF 19-20
Unidad declarada de materiales para HuellaChile
Síntesis | HuellaChile | Guía sectorial HCP de construcción | 1.6.3, tabla 4 | PDF 19-20

La guía de construcción indica definir una unidad declarada para la cuantificación, reporte y reconocimiento en el programa. Ejemplos son 1 m³ de hormigón con clase resistente y punto de entrega, o 1 tonelada de cemento gris a la salida de planta. La regla de categoría de producto permite precisar la especificación.

¿Qué tipo de material, regla de categoría y condición de entrega corresponden?

[2] NCH_unidad.txt | PDF 29-30
Unidad funcional, unidad declarada y flujo de referencia
Síntesis | NCh-ISO 14067:2019 | 6.3.3 | PDF 29-30

La unidad funcional expresa un desempeño medible. La unidad declarada se reserva para una HCP parcial. Si se adoptan reglas de categoría de producto (HCP-RCP), la unidad se ajusta a esas reglas. El flujo de referencia especifica cuánto producto se requiere para satisfacer la unidad seleccionada.

¿Qué prestación o cantidad se estudia y qué flujo la satisface?

[3] MAN_generales.txt | PDF 13-14
Datos generales de HuellaChile
Síntesis | HuellaChile | Manual de proveedor minero v1.0 (2024) | 2.1 | PDF 13-14

El manual de la plataforma para proveedores mineros describe el nombre del producto o servicio, el año de los datos, el tipo, la unidad declarada y la cantidad producida en el período. Una descripción adicional ayuda a interpretar la unidad. La producción anual y la unidad de referencia son campos diferentes.

¿La producción del año está expresada en la misma unidad elegida para el producto?

[4] MIN_servicio.txt | PDF 30-33
Unidad declarada de servicios prestados a la minería en Chile
Síntesis | HuellaChile | Guía HCP de proveedores mineros v1.0 (2026) | cap. 4, tabla 4 | PDF 30-33

Para el módulo de HuellaChile de proveedores mineros se define una unidad declarada. Ejemplos de servicios son una hora de mantención ejecutada, un menú entregado en faena, una muestra analizada o un pasajero·km. El contrato permite precisar la prestación, sus condiciones y cómo contar unidades completadas.

¿Qué servicio recibe el cliente y con qué registro acredita la cantidad ejecutada?
```

## Mantención de equipos

```text
python -m src.rag_indexer --local --buscar "¿Qué unidad declarada se usa para el servicio de mantención en minería?"
Modo local de prueba (coincidencia de palabras)

[1] NCH_unidad.txt | PDF 29-30
Unidad funcional, unidad declarada y flujo de referencia
Síntesis | NCh-ISO 14067:2019 | 6.3.3 | PDF 29-30

La unidad funcional expresa un desempeño medible. La unidad declarada se reserva para una HCP parcial. Si se adoptan reglas de categoría de producto (HCP-RCP), la unidad se ajusta a esas reglas. El flujo de referencia especifica cuánto producto se requiere para satisfacer la unidad seleccionada.

¿Qué prestación o cantidad se estudia y qué flujo la satisface?

[2] MIN_servicio.txt | PDF 30-33
Unidad declarada de servicios prestados a la minería en Chile
Síntesis | HuellaChile | Guía HCP de proveedores mineros v1.0 (2026) | cap. 4, tabla 4 | PDF 30-33

Para el módulo de HuellaChile de proveedores mineros se define una unidad declarada. Ejemplos de servicios son una hora de mantención ejecutada, un menú entregado en faena, una muestra analizada o un pasajero·km. El contrato permite precisar la prestación, sus condiciones y cómo contar unidades completadas.

¿Qué servicio recibe el cliente y con qué registro acredita la cantidad ejecutada?

[3] MAN_generales.txt | PDF 13-14
Datos generales de HuellaChile
Síntesis | HuellaChile | Manual de proveedor minero v1.0 (2024) | 2.1 | PDF 13-14

El manual de la plataforma para proveedores mineros describe el nombre del producto o servicio, el año de los datos, el tipo, la unidad declarada y la cantidad producida en el período. Una descripción adicional ayuda a interpretar la unidad. La producción anual y la unidad de referencia son campos diferentes.

¿La producción del año está expresada en la misma unidad elegida para el producto?

[4] PACT_envase.txt | PDF 27-28
Unidad declarada y envase
Síntesis | PACT Methodology v3.0 | 3.2.4, recuadro 3 y tabla 4 | PDF 27-28

En PACT, la cantidad de producto declarada excluye el peso del envase. La metodología recomienda considerar las emisiones del embalaje en la huella. Para una unidad expresada en litros se comunica también la información de masa correspondiente.

¿Se conoce la masa neta del contenido y la composición del envase por separado?
```
