# Diagramas — Viajes Aventura

**TI3021 · Programación Orientada a Objeto Seguro · ES4**

Diagramas del modelado de la solución, del [informe técnico grupal](../../Informe/README.md). Están escritos en Markdown con [Mermaid](https://mermaid.js.org/), así que GitHub los dibuja directamente al abrir cada archivo.

| # | Diagrama | Archivo |
|---|---|---|
| 01 | Casos de uso | [01_casos_de_uso.md](01_casos_de_uso.md) |
| 02 | Diagrama de clases (dominio + servicios e infraestructura + presentación) | [02_diagrama_de_clases.md](02_diagrama_de_clases.md) |
| 03 | BPMN — Creación de un paquete y su salida | [03_gestion_de_paquetes_bpmn.md](03_gestion_de_paquetes_bpmn.md) |
| 04 | BPMN — Reserva y pago completo | [04_reserva_y_pago_bpmn.md](04_reserva_y_pago_bpmn.md) |
| 05 | Modelo relacional | [05_modelo_relacional.md](05_modelo_relacional.md) |

## Alcance

Los diagramas corresponden a la revisión del 17/12/2026 sobre [`5f6dc7a`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/5f6dc7ab4a6f382b09522b81682d8f4f78d8ae21). RF17 permite filtrar salidas desde ventas y administración. El catálogo distingue las tarifas vigentes de los importes publicados. En una instalación local, H09 confirma la venta en SQLite. En modo vinculado, H14 mantiene la solicitud pendiente hasta recibir la decisión de Supabase. El indicador de movilización de RF19 continúa como dato opcional.

La ventana se abre por defecto. H13 y RF25 tienen cobertura parcial. La ventana permite iniciar y cerrar sesión, usar el menú del rol, administrar cuentas, consultar el catálogo, buscar reservas y ver reportes según los permisos. En modo local, administración también puede resolver cancelaciones totales. El alta de clientes, la confirmación de reservas, la gestión de cambios y cancelaciones por el vendedor y la edición del catálogo se realizan en la consola. Los cambios de reservas y las cancelaciones están disponibles solo en modo local. Para iniciar los menús de consola se usa `python main.py --consola` con el entorno virtual activo.