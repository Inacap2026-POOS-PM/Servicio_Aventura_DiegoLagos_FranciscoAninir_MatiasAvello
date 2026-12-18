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
| 06 | BPMN — Cancelación y devolución | [06_cancelacion_y_devolucion_bpmn.md](06_cancelacion_y_devolucion_bpmn.md) |

## Alcance

Describe la versión de `main` del 17/12/2026, cuya suite completa de 120 pruebas se aprobó en [`4ed21bb`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/4ed21bb). RF17 permite filtrar salidas desde ventas y administración. El catálogo distingue las tarifas vigentes de los importes publicados. En una instalación local, H09 confirma la venta en SQLite. En modo vinculado, H14 mantiene la solicitud pendiente hasta recibir la decisión de Supabase. El indicador de movilización de RF19 continúa como dato opcional.

La ventana se abre por defecto. H13 y RF25 se validaron en escritorio el 17/12 con los tres roles. La ventana permite gestionar cuentas, destinos, guías, paquetes y salidas según el rol. El vendedor registra clientes, filtra salidas, confirma ventas y consulta el historial. En modo local puede corregir observaciones y cancelar cupos. Administración resuelve las solicitudes pendientes (todas las cancelaciones totales y las parciales pedidas con menos de 48 horas de anticipación) y consulta los reportes y la actividad de los vendedores. El vendedor además actualiza el contacto de sus clientes, guarda comprobantes en TXT y consulta sus ventas. Cada usuario cambia su contraseña en «Mi perfil». En modo vinculado el vendedor consulta sus solicitudes. Solo la respuesta de Supabase confirma la venta. Para iniciar los menús de consola se usa `python main.py --consola` con el entorno virtual activo.
