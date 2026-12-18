# Viajes Aventura · Bitácora consolidada de IA

**TI3021 · Evaluación Sumativa 4 · Corte del 17/12/2026**

Los diez registros individuales reúnen las consultas, las propuestas recibidas, las decisiones de cada integrante y el alcance de las comprobaciones. La tabla resume los cambios y enlaza los registros originales. Las pruebas de versiones anteriores se conservan en su contexto y no se suman a la ejecución completa más reciente, de 119 pruebas, del 17/12/2026.

## Decisiones y comprobaciones

| Registro original | Ajuste realizado o decisión tomada | Cómo se revisó |
|---|---|---|
| [Diego Lagos · Parte 1](bitacora_diego_parte_1.md) | Se separó al cliente del personal con acceso y se corrigieron la numeración de los requisitos y las fechas del proyecto. | La comparación del informe base con los diagramas y el plan produjo seis observaciones en la [matriz](../docs/trazabilidad_y_revision.md). La revisión final del equipo permanece abierta. |
| [Diego Lagos · Parte 2](bitacora_diego_parte_2.md) | Se revisaron los responsables y se descartó cerrar tareas antes de comprobar sus criterios. | El registro describe la creación del superadministrador, el inicio de sesión y el alta de un vendedor en una copia aislada. |
| [Diego Lagos · Parte 3](bitacora_diego_parte_3.md) | Se programó la ventana gráfica sobre los servicios existentes, sin rehacer lo que ya estaba hecho. La IA corrigió la tabla y el ancho del reporte al revisar sus capturas, y la redacción de la evidencia del clon limpio. | 82 pruebas aprobadas con Tkinter, 7 omitidas sin Tkinter, clon limpio desde GitHub siguiendo el README y capturas 22 a 25 de la ventana real. |
| [Diego Lagos · Parte 4](bitacora_diego_parte_4.md) | Diseño negro con naranjo sin reprogramar las vistas y ampliación del 17/12 (clientes, comprobante, perfil, 48 horas, reportes de ventas, filtros y estados). Se corrigieron la contraseña con `•`, el RUT sin guion y la hora UTC del comprobante; transporte y guías ampliadas quedan como trabajo futuro. Se corrigió el aviso de bloqueo que revelaba qué cuentas existen y el inicio del superadministrador, que no cabía en la ventana. El informe sumó objetivos, orden del trabajo, conclusiones, diagramas como imágenes y versiones en Word y PDF. | 100 de 100 pruebas en el equipo de Diego (Python 3.14 con Tk 8.6), 120 de 120 tras los arreglos y la ventana validada con los tres roles y capturas de la ventana real con datos ficticios. |
| [Francisco Aniñir · Parte 1](bitacora_francisco_parte_1.md) | Se separaron las acciones del usuario de los controles de autenticación y disponibilidad. Se precisó el margen sobre el precio final. | El registro consigna la revisión de Mermaid y el ejemplo de RN02 con costo de $15.000, margen del 25 % y precio de $20.000. |
| [Francisco Aniñir · Parte 2](bitacora_francisco_parte_2.md) | Se integraron el cálculo del precio, la agenda y la oferta de salidas. Se corrigió un dato de correo en las pruebas de esa versión. | El registro documenta la repetición de las pruebas después de corregir el dato y las comprobaciones de vigencia y disponibilidad. |
| [Francisco Aniñir · Parte 3](bitacora_francisco_parte_3.md) | Revisión de la documentación de la ampliación antes de subirla y corrección de cifras de pruebas, la redacción de la regla de 48 horas y los requisitos e historias que faltaban en el informe. | Se aplicaron los commits sobre una copia nueva de `main` (hasta `98903f6`) y se ejecutaron las 119 pruebas con Tk: todas aprobadas. |
| [Matías Avello · Parte 1](bitacora_matias_parte_1.md) | Se distinguió al vendedor que registra la operación del cliente que compra. | Se contrastaron los casos de uso con un ejemplo de una reserva de dos cupos. Fue una revisión documental. |
| [Matías Avello · Parte 2](bitacora_matias_parte_2.md) | Se ajustó la creación de tablas e índices a la sintaxis de SQLite y se revisaron el acceso y las consultas parametrizadas. | El registro atribuye a la revisión asistida 15 pruebas automatizadas en un entorno virtual para la versión inicial de H01–H03. |
| [Matías Avello · Parte 3](bitacora_matias_parte_3.md) | Se distinguió el reintento de una nueva venta y se compartieron validaciones mediante la jerarquía de Persona. | Se documentaron la disputa local por el último cupo, la reversión de la operación, los reintentos y cuatro pruebas de Persona. |

## Seguimiento

La [decisión sobre H09 y H14](../docs/trazabilidad_y_revision.md#h09-y-h14--decisión-de-confirmación) aclara la duda registrada en la tercera parte de Matías. En modo local, SQLite puede confirmar la venta. En modo vinculado, el cliente recibe una referencia y la venta se confirma cuando Supabase la acepta.

Las [evidencias de la issue #26](../docs/evidencias/README.md) separan las observaciones manuales de las comprobaciones automatizadas. La [tabla de aceptación](../README.md#aceptación-por-criterio) identifica las pruebas y las tareas pendientes. Cada integrante debe revisar su registro antes de la entrega y explicar durante la defensa qué aceptó, qué descartó y cómo lo verificó.
