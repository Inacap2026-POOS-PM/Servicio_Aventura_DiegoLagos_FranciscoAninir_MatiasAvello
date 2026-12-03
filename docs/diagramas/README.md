# Diagramas — Servicio Aventura

**TI3021 · Programación Orientada a Objeto Seguro · ES4**

Diagramas del sistema para la agencia de viajes, alineados con la estructura del proyecto (`dominio/`, `aplicacion/`, `infraestructura/`, `presentacion/`, `supabase/sql/`). Están escritos en Markdown con [Mermaid](https://mermaid.js.org/), así que GitHub los dibuja directamente al abrir cada archivo.

| # | Diagrama | Archivo |
|---|---|---|
| 01 | Casos de uso | [01_casos_de_uso.md](01_casos_de_uso.md) |
| 02 | Diagrama de clases (dominio + servicios e infraestructura) | [02_diagrama_de_clases.md](02_diagrama_de_clases.md) |
| 03 | BPMN — Gestión de paquetes | [03_gestion_de_paquetes_bpmn.md](03_gestion_de_paquetes_bpmn.md) |
| 04 | BPMN — Reserva y pago | [04_reserva_y_pago_bpmn.md](04_reserva_y_pago_bpmn.md) |
| 05 | Modelo relacional | [05_modelo_relacional.md](05_modelo_relacional.md) |

## ⚠️ Propuestas para revisar en grupo

Cuando se armaron estos diagramas los archivos del proyecto todavía estaban vacíos, así que estos detalles son **propuestas** y hay que confirmarlos:

1. **Salida:** es una fecha concreta de un paquete, con su cupo y su guía. Un paquete puede tener varias salidas, y se reserva una salida, no el paquete.
2. **Guía:** no hay `dominio/guia.py`, así que el guía quedó como un campo de `Salida`. El choque de fechas se revisa con `Salida.se_cruza_con()`. Si se quiere una clase `Guia`, hay que agregar el archivo.
3. **Persona:** se propone una clase abstracta `Persona` (heredada por `Cliente` y `Usuario`) para cumplir el pilar de herencia. Habría que agregar `dominio/persona.py`.
4. **RepositorioBase:** clase abstracta para los 6 repositorios. Puede ir en `infraestructura/repositorio_base.py`.
5. **Pagos:** una reserva puede pagarse en partes (abono y saldo). Estados de la reserva: `pendiente_pago`, `confirmada` y `cancelada`. Métodos de pago: efectivo, débito, crédito y transferencia.
6. **Devoluciones:** el porcentaje a devolver depende de los días de anticipación con que se cancela (`Cancelacion.porcentaje_devolucion()`). Falta definir la política, por ejemplo: 15 días o más devuelve el 100 %, de 7 a 14 días el 50 % y menos de 7 días nada.
7. **Sin conexión:** si Supabase no responde, la operación se guarda en SQLite y se encola en `operacion_sincronizada`.
8. **Rol "agente":** reemplaza al "vendedor" del informe.

## Cómo editar un diagrama

1. Abre el archivo `.md` y modifica el bloque que empieza con ` ```mermaid `.
2. Para ver el resultado antes de subirlo, pega el bloque en <https://mermaid.live>.
3. Haz commit y push: GitHub lo dibuja solo.
