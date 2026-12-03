# Diagramas — Viajes Aventura

**TI3021 · Programación Orientada a Objeto Seguro · ES4**

Diagramas del modelado de la solución, según el informe integrado del equipo (sección 8). Están escritos en Markdown con [Mermaid](https://mermaid.js.org/), así que GitHub los dibuja directamente al abrir cada archivo.

| # | Diagrama | Archivo |
|---|---|---|
| 01 | Casos de uso | [01_casos_de_uso.md](01_casos_de_uso.md) |
| 02 | Diagrama de clases (dominio + servicios e infraestructura) | [02_diagrama_de_clases.md](02_diagrama_de_clases.md) |
| 03 | BPMN — Creación de un paquete y su salida | [03_gestion_de_paquetes_bpmn.md](03_gestion_de_paquetes_bpmn.md) |
| 04 | BPMN — Reserva y pago completo | [04_reserva_y_pago_bpmn.md](04_reserva_y_pago_bpmn.md) |
| 05 | Modelo relacional | [05_modelo_relacional.md](05_modelo_relacional.md) |

## Diferencias con las figuras del informe

Para que los diagramas calcen con el texto del informe y con las carpetas del proyecto, hay cuatro ajustes respecto de las figuras:

1. **Clases de servicios e infraestructura (2.2):** se usan las clases de `aplicacion/`, `infraestructura/` y `sqlite/`, con cifrado, HMAC y sincronización. La Figura 4 del informe todavía muestra la versión anterior (`ConexionBD` y cuatro DAO).
2. **Modelo relacional:** se agrega la tabla `operacion_sincronizada`, que el informe describe en RNF08, RN04 y la sección 8.4.
3. **BPMN de reserva:** los carriles son los participantes (Vendedor y Sistema), con los mismos pasos que la Figura 5.
4. **Casos de uso:** se agrega "Cerrar sesión", que aparece en la tabla de trazabilidad (RF02).

**Pendiente:** confirmar con el docente el significado del indicador de movilización de RF19.

## Cómo editar un diagrama

1. Abre el archivo `.md` y modifica el bloque que empieza con ` ```mermaid `.
2. Para ver el resultado antes de subirlo, pega el bloque en <https://mermaid.live>.
3. Haz commit y push: GitHub lo dibuja solo.
