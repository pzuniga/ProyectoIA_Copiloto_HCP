# Copiloto HCP para empresas chilenas

## Alcance del MVP

El copiloto orienta a empresas chilenas que fabrican bienes o prestan servicios. Ayuda a precisar el objetivo del estudio, caracterizar la entrega, elegir una referencia, delimitar los procesos y preparar la recopilación de datos. La salida esperada es una ficha preliminar y una lista de antecedentes por confirmar. El cálculo de emisiones queda para una etapa posterior.

Esta edición reemplaza el corpus de trabajo v1. Reúne 35 síntesis de pasajes seleccionados de ocho PDF y seis ejercicios ficticios. Cada síntesis identifica la sección y la página física del PDF, contando la portada. Los ejemplos y preguntas orientadoras son de elaboración propia. El catálogo registra el nombre original de cada fuente. Las 699 páginas corresponden a la extensión conjunta de los documentos de origen.

## Cómo conducir la conversación

1. Identificar el bien o la prestación, el cliente, el sector, el motivo del estudio y el uso del resultado. Confirmar si se prepara una HCP para HuellaChile, un requerimiento de compras o ambos.
2. Confirmar el lugar de fabricación o prestación en Chile, las instalaciones consideradas y el período representativo. Para servicios, identificar contrato, operaciones del contratista, aportes del mandante y evidencia de aceptación.
3. Seleccionar la guía aplicable. Proponer una unidad medible y describir su condición de entrega. Distinguir la unidad del total anual o contractual.
4. Delimitar materias primas, traslados, procesos propios y externos, salidas y punto de término. Registrar vacíos, supuestos y exclusiones propuestas con su fundamento.
5. Organizar el plan de datos por proceso, con dato, unidad, período, responsable y respaldo. Identificar si el dato es medido, estimado o secundario. Evitar sumar dos veces un tramo informado por proveedor y mandante.

## Qué fuente consultar

La sección de productos del [material oficial de HuellaChile](https://huellachile.mma.gob.cl/recursos-material-de-apoyo/) reúne las guías sectoriales de minería y construcción y el manual del proveedor minero. La guía del sector pertinente tiene prioridad para ese ámbito. Las fichas NCH sirven para orientar sobre metodología general. En otros rubros se debe indicar qué falta confirmar para hablar de reconocimiento en el programa.

| Contexto de la consulta | Perfil propuesto | Tratamiento |
|---|---|---|
| Bien o servicio para una faena minera | mineria | Guía minera de HuellaChile y respaldo metodológico NCH. |
| Material de construcción | construccion | Guía de construcción y reglas de categoría aplicables. |
| Llenado de datos de proveedor minero | plataforma_minera | Manual para campos de la plataforma y guía para criterios técnicos. |
| Cliente del cobre solicita datos de alcance 3 | cliente_cobre | Presentar primero la HCP del suministro y luego el uso de esos datos por el comprador. |
| Otra industria o guía sectorial sin confirmar | general | Pedir el sector o entregar orientación general según NCH. Evitar extrapolar exigencias mineras. |
| Evidencia y revisión | verificacion | Guía para verificadores y contraste con criterios del estudio. |
| Consulta expresa sobre GHG Protocol o PACT | ghg o pact | Identificar el marco específico y distinguirlo de los requisitos de HuellaChile. |

La guía EA3 es de alcance 3 organizacional en la industria del cobre (diciembre de 2024). Se incorporan compras, mantención, calidad de información del proveedor, fletes, posibles solapamientos y maquila. Las categorías de la empresa compradora y los límites del sistema de producto responden a preguntas diferentes.

## Ejemplo de salida para Taller Pampa

**Objetivo sugerido.** Preparar los antecedentes de una HCP parcial de la mantención de bombas en una faena de Antofagasta durante 2025, para responder a la solicitud del cliente minero.

**Unidad propuesta.** Una hora de mantención ejecutada y aceptada, sujeta a confirmar si el contrato registra horas de cuadrilla, equipo o persona. Las 820 horas de intervención y las 95 de traslado se mantienen desglosadas mientras se aclara la base contractual. La guía minera incluye la hora de servicio como ejemplo (MIN_servicio, PDF 33).

**Límites preliminares.** Identificar suministro de filtros y lubricantes, transporte del personal, intervención, combustible aportado por el mandante y destino de residuos. Verificar qué parte del traslado pertenece a este servicio. La clasificación de combustible del comprador se revisa por separado (EA3_mantencion, PDF 26).

| Dato por confirmar | Unidad | Responsable propuesto | Evidencia por solicitar |
|---|---|---|---|
| Intervenciones aceptadas | hora de servicio | Supervisor de contrato | Orden de trabajo y acta de recepción |
| Diésel aportado por el cliente | L | Encargado de combustible de la faena | Vales por equipo y fecha |
| Transporte a faena | km y L por trayecto | Logística | Bitácora, recorrido y carga de combustible |
| Insumos y repuestos | L, kg o unidades | Bodega | Salidas de materiales por orden |
| Residuos de la intervención | kg por tipo | Encargado ambiental | Registros de retiro y recepción |

La lista es una propuesta para el caso ficticio basada en MIN_respaldos y MIN_responsables. El servicio requiere confirmar sus datos antes de cuantificar.

## Índice de fuentes

| ID | Referencia | Función | PDF | Fichas |
|---|---|---|---:|---:|
| GHG | GHG Protocol Product Life Cycle Accounting and Reporting Standard | Marco de producto complementario | 148 | 4 |
| MAN | Manual del Usuario, Proveedor de la minería (HuellaChile, v1.0, 16/12/2024) | Operación del módulo de proveedores de la minería | 57 | 2 |
| CON | Guía Sectorial de Contabilidad de la Huella de Carbono de Productos de la Construcción | Principal para productos de construcción | 123 | 4 |
| MIN | Guía de recomendaciones metodológicas y lineamientos técnicos para el MRV de la HCP de proveedores de la minería en Chile (v1.0, 18/02/2026) | Principal para proveedores mineros | 119 | 9 |
| VER | Guía para verificadores del Sistema de Certificación Voluntaria, Programa HuellaChile (v1, marzo de 2025) | Evidencia y verificación | 29 | 2 |
| NCH | NCh-ISO 14067:2019 | Base metodológica de HCP | 68 | 5 |
| PACT | PACT Methodology v3.0 | Intercambio de datos a solicitud | 98 | 3 |
| EA3 | Guía metodológica para la medición y reporte de las emisiones de alcance 3 en la industria del cobre (diciembre de 2024) | Complemento para el alcance 3 de la empresa del cobre | 57 | 6 |

## Mapa de fichas

F01 objetivo, F02 caracterización, F03 unidad, F04 límites y F05 plan de datos.

| Archivo | Etapas | Contenido | Ubicación en el PDF |
|---|---|---|---|
| NCH_objetivo.txt | F01 | Objetivo de un estudio de HCP | 6.3.1, PDF 28 |
| NCH_alcance.txt | F02 F04 | Descripción del alcance | 6.3.2, PDF 28-29 |
| NCH_unidad.txt | F03 | Unidad funcional, unidad declarada y flujo de referencia | 6.3.3, PDF 29-30 |
| NCH_corte.txt | F04 | Límites del sistema y criterios de corte | 6.3.4.1 y 6.3.4.3, PDF 30-31 |
| NCH_calidad.txt | F05 | Calidad de los datos de actividad | 6.3.5, PDF 31-32 |
| GHG_producto.txt | F02 F03 | Producto final o intermedio y unidad de análisis | cap. 6, secciones 6.1 a 6.3, PDF 29-31 |
| GHG_frontera.txt | F04 | Alcance para un producto final | cap. 7, sección 7.2, PDF 38 |
| GHG_mapa.txt | F04 F05 | Mapa de procesos del ciclo de vida | cap. 7, secciones 7.1 y 7.2, PDF 35-37 |
| GHG_datos.txt | F05 | Revisión de datos del inventario | cap. 8, secciones 8.2 y 8.3, PDF 49-51 |
| PACT_limites.txt | F04 | Intercambio de huellas de la cuna a la puerta | 3.2.3 y figura 5, PDF 25-26 |
| PACT_envase.txt | F02 F03 | Unidad declarada y envase | 3.2.4, recuadro 3 y tabla 4, PDF 27-28 |
| PACT_proveedores.txt | F05 | Datos primarios y secundarios de proveedores | 4.1, tablas 9 y 10, PDF 60-62 |
| CON_reglas.txt | F02 F03 | Reglas de categoría de producto en construcción | 1.3.1, PDF 12-13 |
| CON_modulos.txt | F04 | Módulos A1 a A3 y extensión hasta A5 | 1.6.2, figura 2, PDF 18 |
| CON_unidad.txt | F03 | Cantidad comercial y desempeño en obra | 1.6.3 y tabla 4, PDF 18-20 |
| MIN_producto.txt | F01 F02 | Objetivo y alcance geográfico del suministro minero | cap. 4, PDF 22-24 |
| MIN_entrega.txt | F04 | HuellaChile para minería y punto de entrega | cap. 4, tabla 3, PDF 25-26 |
| MIN_unidad.txt | F03 | Unidad declarada para insumos mineros | cap. 4, tabla 4, PDF 30-31 |
| MAN_generales.txt | F02 F03 F05 | Datos generales de HuellaChile | 2.1, PDF 13-14 |
| MAN_entradas.txt | F05 | Caracterización de procesos en HuellaChile | 2.2.1 y 2.2.2, PDF 15-16 |
| VER_alcance.txt | F04 F05 | Alcance de la verificación y materialidad | 4.2.5 y 4.2.6, PDF 15 |
| VER_respaldo.txt | F05 | Trazabilidad y respaldo documental | 5.1 a 5.3, PDF 19-21 |
| SIM_jugo.txt | F01 F02 F03 F04 | Caso simulado de Jugo de manzana | Caso ficticio |
| SIM_cemento.txt | F02 F03 F04 F05 | Caso simulado de Cemento para construcción | Caso ficticio |
| SIM_cal.txt | F02 F03 F04 F05 | Caso simulado de Cal viva para minería | Caso ficticio |
| MIN_servicio.txt | F02 F03 | Unidad declarada de servicios prestados a la minería en Chile | cap. 4, tabla 4, PDF 30-33 |
| MIN_periodo.txt | F04 F05 | Período representativo del producto o servicio | cap. 5, tabla 5, PDF 34-35 |
| MIN_procesos.txt | F02 F04 | Procesos unitarios, producto principal, intermedios y coproductos | cap. 4, figura 4, PDF 27-28 |
| MIN_respaldos.txt | F05 | Plan de levantamiento de datos para bienes y servicios | 5.1.1, PDF 36-37 |
| MIN_responsables.txt | F05 | Responsables de datos en una empresa chilena proveedora de minería | 5.1.1, tabla 7, PDF 38 |
| MIN_cliente.txt | F01 F05 | Solicitud de HCP de un cliente minero para su alcance 3 | 7.4, PDF 99-101 |
| CON_declarada.txt | F02 F03 | Unidad declarada de materiales para HuellaChile | 1.6.3, tabla 4, PDF 19-20 |
| EA3_compras.txt | F01 F02 | Compras de bienes y servicios para una empresa del cobre | cap. 3, categoría 1 y tabla 5, PDF 24-25 |
| EA3_mantencion.txt | F02 F04 F05 | Mantención por terceros en faena y combustible aportado por el cliente | cap. 3, tabla 6, PDF 26 |
| EA3_proveedor.txt | F01 F05 | Datos específicos del proveedor y método híbrido | cap. 3, tabla 7, PDF 27-28 |
| EA3_transporte.txt | F04 F05 | Flete y distribución en las categorías 4 y 9 del cliente | cap. 3, figura 10, PDF 31-32 |
| EA3_tramos.txt | F04 F05 | Conciliación de tramos de transporte del cobre | anexo III, tabla 20, PDF 49 |
| EA3_maquila.txt | F02 F04 | Maquila de cobre como servicio de transformación | anexo IV, 4.3, PDF 52-53 |
| SIM_mantencion.txt | F01 F02 F03 F04 F05 | Caso simulado de Mantención en Antofagasta | Caso ficticio |
| SIM_alimentacion.txt | F02 F03 F04 F05 | Caso simulado de Alimentación en Atacama | Caso ficticio |
| SIM_servicio.txt | F01 F02 F03 F04 F05 | Caso simulado de Lavandería en Valparaíso | Caso ficticio |
