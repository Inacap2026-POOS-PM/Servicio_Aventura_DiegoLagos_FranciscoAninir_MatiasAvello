# Product Backlog y plan de sprints

**TI3021 · Programación Orientada a Objeto Seguro · ES4** · Criterio 4.1.3

El backlog parte de los requerimientos del informe base (02/12/2026), actualizados según la retroalimentación docente: **RF01–RF25**, **RNF01–RNF12** y las reglas **RN01–RN08**. El 17/12 el equipo agregó **RF26–RF31**, **RN09–RN13** y las historias **H17–H20**. Las clases son los viernes y la ES4 dura cuatro semanas, de la semana 15 a la 18.

## Reglas del backlog

1. Cada ítem es una historia: *como [rol] quiero [acción] para [beneficio]*.
2. Cada historia tiene criterios de aceptación, o sea, cómo se sabe que está terminada.
3. Cada historia tiene un responsable y un sprint. El responsable responde por la historia, pero cualquiera del equipo puede ayudar.
4. Describe la versión de `main` del 17/12/2026, cuya suite completa de 120 pruebas se aprobó en [`4ed21bb`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/4ed21bb). La prioridad MoSCoW conserva el orden de trabajo acordado. La evidencia de prueba y el cierre de cada issue se registran por separado.

## Plan de sprints

| Iteración | Fechas | Objetivo | Cierra con |
|---|---|---|---|
| **Sprint 1** · Organización y diseño | vie 27/11 – jue 03/12 | Requerimientos, modelado, roles, backlog y carta Gantt | **C16** (vie 04/12): parte teórica y planificación del Sprint 2 |
| **Sprint 2** · Implementación del núcleo | vie 04/12 – jue 10/12 | Base de datos, acceso seguro, catálogo y reservas funcionando | **C17** (vie 11/12): sesión de trabajo y revisión de avance |
| **Cierre** | vie 11/12 – vie 18/12 | Completar lo pendiente, pruebas de aceptación e Informe Técnico Grupal (hay clases el mié 16/12, el jue 17/12 y el vie 18/12) | **Defensas individuales y entrega del informe y código** (vie 18/12; entrega en el AAI hasta las 23:00) |

Las fechas detalladas y sus dependencias están en la [carta Gantt](carta_gantt.md), actualizada al nuevo calendario (issue #5).

## Sprint Backlog · Sprint 1 (organización y diseño)

| Issue | Tarea | Responsable | Estado |
|---|---|---|---|
| #1 | Requerimientos funcionales | Francisco | [RF01–RF25 publicados](../requerimientos/01_requerimientos_funcionales.md) · issue cerrada |
| #2 | Requerimientos no funcionales | Matías | [RNF01–RNF12 y RN01–RN08](../requerimientos/02_requerimientos_no_funcionales.md) · issue cerrada |
| #3 | Roles y responsabilidades | Diego | [Roles y responsabilidades](roles.md) · issue cerrada. Revisiones registradas por tarea. |
| #4 | Backlog | Diego | Backlog aprobado el 11/12, Sprint Backlog de cada iteración y [registro de reuniones](registro_reuniones.md) · issue cerrada el 18/12 |
| #5 | Carta Gantt | Diego | [carta_gantt.md](carta_gantt.md), actualizada al nuevo calendario (09/12), terminada |
| #6 | Diagrama de casos de uso | Francisco | [Casos de uso](../diagramas/01_casos_de_uso.md) · issue cerrada |
| #7 | Diagramas BPMN | Matías | [Gestión de paquetes](../diagramas/03_gestion_de_paquetes_bpmn.md) y [reserva y pago](../diagramas/04_reserva_y_pago_bpmn.md) · issue cerrada |
| #8 | Clases | Francisco y Matías | Francisco revisó el UML el 16/12, según el commit [`693d113`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/693d113) y el comentario de [#8](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/8#issuecomment-7785225566) · issue cerrada el 18/12 |
| #9 | Modelo de datos | Matías | [Modelo relacional](../diagramas/05_modelo_relacional.md) · issue cerrada |
| #10 | Matriz e informe único | Diego | [Informe conjunto de #10 y #25](../../Informe/README.md) con la [matriz](../trazabilidad_y_revision.md) vinculada · issue cerrada el 18/12 |

## Sprint Backlog · Sprint 2 (núcleo, 04/12 al 10/12)

El Sprint 2 planificó las historias con «2» en la columna Sprint del Product Backlog, más las correcciones que dejó la revisión docente del 04/12. Al cerrar el sprint, el 10/12, estaban terminados el acceso seguro y el registro de clientes; lo demás pasó a la etapa de cierre.

| Historia o issue | Tarea | Responsable | Resultado al 10/12 | Dónde terminó |
|---|---|---|---|---|
| H01–H03 | Base SQLite, cuentas por rol e inicio de sesión con bcrypt y bloqueo | Matías | Terminada: [`7e8f44a`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/7e8f44a) del 06/12 | Sprint 2 |
| H09 (1/2) · #19 | Registro y búsqueda de clientes con RUT validado y datos cifrados | Matías | Terminada: [`d18b256`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/d18b256) y [`11a50c2`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/11a50c2) del 10/12 | Sprint 2 · issue cerrada el 10/12 |
| #5 y #6 | Correcciones del 04/12: carta Gantt al nuevo calendario y casos de uso | Diego y Francisco | Commits del 09/12 y del 10/12; #5 cerrada el 09/12 y #6 el 12/12 | Sprint 2 |
| H04 · #13 | Registrar, modificar, retirar y listar destinos | Matías | Sin terminar | Cierre: [`732dd24`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/732dd24) del 12/12, issue cerrada el 14/12 |
| H09 (2/2) · #20 | Confirmar la reserva con pago completo | Matías | Sin terminar | Cierre: [`17e05f8`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/17e05f8) del 11/12, issue cerrada el 14/12 |
| H13 (1/2) · #11 | Ventana de inicio de sesión y menú según el rol | Diego | Sin terminar | Cierre: [`73778af`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/73778af) del 16/12, issue cerrada el 17/12 |
| H05–H08 y H10 · #14 a #17 y #21 | Guías, paquetes y salidas, precio, oferta vendible y búsqueda de reservas | Matías, Francisco y Diego | Sin terminar | Cierre (ver la tabla siguiente) |

## Sprint Backlog · Cierre (11/12 al 18/12)

Incluye lo que pasó del Sprint 2, las historias previstas para el cierre y las issues que se abrieron después de las revisiones del 11/12 y el 14/12. Estado según GitHub al 18/12.

| Historia o issue | Tarea | Responsable | Estado al 18/12 |
|---|---|---|---|
| H04 · #13 | Destinos (viene del Sprint 2) | Matías | Cerrada el 14/12 |
| H05 · #14 y #31 | Guías con datos cifrados y bloqueo de salidas que se cruzan | Matías (guías) y Francisco (agenda y revisión) | Cerradas el 17/12 y el 18/12 |
| H06 a H08 y H16 · #15 a #18 | Paquetes y salidas, precio por persona, oferta vendible, reutilización y filtros | Francisco | Cerradas el 14/12 |
| H09 (2/2) · #20 | Reserva con pago completo (viene del Sprint 2) | Matías | Cerrada el 14/12 |
| H10 a H12 · #21 a #23 | Búsqueda e historial, cancelaciones y devoluciones, reportes por período | Diego | Cerradas el 17/12 |
| H13 · #11, #12 y #30 | Ventana por rol y menús de consola | Diego (ventana) y Matías (consola) | Cerradas el 17/12 |
| H14 · #26 | Sincronización con Supabase («Debería») | Matías | Cerrada el 18/12 |
| H15 · #24, #32 y #33 | Pruebas de aceptación, pruebas de seguridad, README y alcance final | Diego | Cerradas el 17/12 y el 18/12 |
| #27 y #28 | Datos de ejemplo y correspondencia del código con el diagrama de clases | Matías | Cerradas el 17/12 |
| H17, H19 y H20 · #35 | Clientes, comprobante TXT y perfil (cambio de alcance del 17/12) | Diego | Cerrada el 17/12 |
| #34 | Gestión de paquetes y salidas: transporte, capacidad, estados y precios históricos | Diego | Abierta · parcial: estados derivados de las salidas y precio contratado; transporte y ampliación de guías quedan como trabajo futuro |
| #25 | Informe técnico grupal | Diego (todos aportan) | Abierta hasta subir la entrega al AAI |
| #29 | Revisión cruzada y ensayo de la defensa | Los tres | Abierta |

## Product Backlog (implementación)

El equipo puede comparar cada historia con su implementación y con los criterios de aceptación. La columna de prioridad conserva las categorías «Debe» y «Debería» de la planificación aprobada. La columna de estado muestra qué hay en el código. H14 conserva la prioridad «Debería» indicada por el docente el 11 y el 14 de diciembre.

| ID | Historia | Requerimientos | Estado de implementación | Sprint | Responsable | Prioridad MoSCoW |
|---|---|---|---|---|---|---|
| H01 | Como equipo quiero la base SQLite con todas las tablas y sus repositorios para guardar los datos del sistema. | RNF04, RNF08, RNF09 | Implementada | 2 | Matías | Debe |
| H02 | Como superadministrador quiero crear, modificar y desactivar cuentas de vendedor y de administrador para controlar quién usa el sistema. | RF03, RF04, RNF06 | Implementada | 2 | Matías | Debe |
| H03 | Como usuario quiero iniciar y cerrar sesión con mi contraseña para que nadie más opere con mi cuenta. | RF01, RF02, RNF01–RNF03 | Implementada | 2 | Matías | Debe |
| H04 | Como administrador quiero registrar, modificar, retirar y listar destinos para mantener el catálogo al día. | RF05–RF08 | Implementada | 2 | Matías | Debe |
| H05 | Como administrador quiero registrar guías y que el sistema impida asignar un guía a dos salidas que se cruzan para organizar las asignaciones y evitar viajes sin un guía disponible. | RF09, RF10, RN07 | Implementada | 2 | Matías (guías), Francisco (agenda y revisión) | Debe · RF10 y RN07, Debería · RF09 |
| H06 | Como administrador quiero crear un paquete con uno o más destinos y programar sus salidas con fechas, punto de encuentro, guía y cupos para ofrecer viajes organizados con condiciones claras y capacidad definida. | RF11, RF12, RF15 | Implementada | 2 | Francisco | Debe |
| H07 | Como administrador quiero que el sistema calcule el precio por persona en pesos para evitar errores de cálculo manual, cubrir los costos y aplicar el margen de ganancia acordado. | RF13, RF14, RN01, RN02 | Implementada | 2 | Francisco | Debe |
| H08 | Como vendedor quiero ver solo las salidas vigentes con cupos y su precio final para ofrecer lo que realmente se puede vender. | RF16, RN03, RN06 | Implementada | 2 | Francisco | Debe |
| H09 | Como vendedor quiero registrar al cliente y confirmar una reserva con pago completo y cupos suficientes para entregar un comprobante válido. | RF19–RF21, RN03, RN04, RN08, RNF07, RNF08 | Implementada en SQLite | 2 | Matías | Debe |
| H10 | Como vendedor quiero buscar una reserva por RUT o por código y ver el historial para atender consultas de los clientes. | RF22, RF24 | Implementada | 2 | Diego | Debe |
| H11 | Como vendedor quiero modificar una reserva, cancelar parte de los cupos o pedir la cancelación total, y como administrador quiero resolverla, para atender las solicitudes del cliente y mantener el control de los cupos y las devoluciones. | RF23, RN05 | Implementada en modo local | Cierre | Diego | Debe |
| H12 | Como administrador quiero ver por período los cupos vendidos, la ocupación, las devoluciones y los ingresos para conocer el rendimiento de la agencia. | RF24 | Implementada · datos del equipo | Cierre | Diego | Debe |
| H13 | Como usuario quiero una interfaz de escritorio que me muestre solo las opciones de mi rol para realizar mis funciones de forma clara, segura y sin acceder a operaciones no autorizadas. | RF25, RF04, RNF10 | Implementada · validada en escritorio el 17/12 | 2 y Cierre | Diego (ventana) y Matías (menús de consola) | Debe |
| H14 | Como vendedor de una agencia vinculada a Supabase, quiero guardar una solicitud de reserva cuando no haya conexión y consultar su resultado al recuperarla, para atender al cliente sin duplicar pagos ni comprometer cupos antes de la confirmación. | RF20, RF21, RN03, RN04, RN08, RNF08, RNF10 | Implementada en modo vinculado. [Evidencias de la prueba remota](../evidencias/README.md) | Cierre | Matías | Debería |
| H15 | Como equipo quiero un README con instrucciones de ejecución, pruebas de aceptación y un registro del uso de IA para que la entrega se pueda repetir y defender. | RNF11, RNF12 | Parcial · instalación comprobada y primera venta cronometrada (11 min 30 s, #27). Faltan la revisión final y el ensayo. | 2 y Cierre | Diego (todos aportan) | Debe · RNF12, Debería · RNF11 |
| H16 | Como administrador quiero filtrar salidas por fecha y cupos, y reutilizar un recorrido anterior para programar otra salida. | RF17, RF18 | Implementada | Cierre | Francisco | Debe · RF18, Debería · RF17 |

**Historias agregadas por el equipo el 17/12/2026** (cambio de alcance; issues [#34](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/34) y [#35](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/35)):

| ID | Historia | Requerimientos | Estado de implementación | Sprint | Responsable | Prioridad MoSCoW |
|---|---|---|---|---|---|---|
| H17 | Como vendedor quiero consultar la ficha y el historial de un cliente y actualizar su contacto. | RF26, RN12 | Implementada · [`bca613c`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/bca613c) | Cierre | Diego | Debería |
| H18 | Como vendedor quiero ver mis ventas del período, y como administrador la actividad de cada vendedor. | RF24 | Implementada · [`f323cdf`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/f323cdf) | Cierre | Diego | Debería |
| H19 | Como vendedor quiero ver y guardar en TXT el comprobante de una reserva. | RF29, RN13 | Implementada · [`bca613c`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/bca613c) | Cierre | Diego | Debería |
| H20 | Como usuario quiero ver mis datos y cambiar mi contraseña. | RF30 | Implementada · [`bca613c`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/bca613c) | Cierre | Diego | Debería |

**Cobertura de la versión.** H13 y RF25 se validaron en escritorio el 17/12 con los tres roles. La ventana permite gestionar cuentas, destinos, guías, paquetes y salidas según el rol. El vendedor registra clientes, filtra salidas, confirma ventas y consulta el historial. En modo local puede corregir observaciones y cancelar cupos. Administración resuelve las solicitudes pendientes (todas las cancelaciones totales y las parciales pedidas con menos de 48 horas de anticipación) y consulta los reportes y la actividad de los vendedores. El vendedor además actualiza el contacto de sus clientes, guarda comprobantes en TXT y consulta sus ventas. Cada usuario cambia su contraseña en «Mi perfil». En modo vinculado el vendedor consulta sus solicitudes. Solo la respuesta de Supabase confirma la venta. El objetivo de rendimiento RNF11 requiere una medición en el equipo de demostración.

**Dependencias.** H01 habilita las cuentas y el catálogo. H08 y H09 dependen de que existan salidas publicadas. H10, H11 y H12 usan las ventas registradas. H14 amplía H09 en equipos vinculados.

## Criterios de aceptación

Salen de las columnas "Cómo se verificará" del informe y de los requerimientos actualizados. Cada prueba se registra con el resultado observado y la versión del código. Los criterios son pruebas previstas, no resultados de ejecución.

- **H01:** las tablas del modelo relacional se crean desde `sqlite/esquema_local.sql`. Ninguna consulta arma SQL concatenando texto: un apellido con apóstrofo se guarda y se recupera completo. La base SQLite permite operar sin conexión a internet.
- **H02:** el primer usuario creado es superadministrador. Un vendedor que intenta crear un administrador recibe un rechazo, también en el servicio y no solo en la pantalla.
- **H03:** dos cuentas con la misma contraseña tienen hashes distintos. Una clave de menos de 8 caracteres o sin números se rechaza. Al tercer fallo la cuenta se bloquea 5 minutos (Debe). Una contraseña válida durante el bloqueo no permite iniciar sesión. Tras cerrar sesión hay que volver a autenticarse.
- **H04:** un destino que usa un paquete no se puede eliminar, solo retirar. El listado muestra solo los disponibles.
- **H05** · Al registrar un guía se validan los días habilitados y se protegen los datos de contacto. Al publicar una salida se rechazan las asignaciones que se solapan.
- **H06:** un paquete sin destinos no se guarda. Fechas invertidas o un cupo de cero se rechazan.
- **H07:** con entradas de $12.000, gastos de $3.000 y margen del 25 %, el precio es **$20.000** por persona.
- **H08:** una salida agotada, vencida o ya iniciada no aparece para vender, pero sí en el historial.
- **H09:** un RUT con dígito verificador incorrecto o un correo mal formado se rechazan. Con un solo cupo y dos confirmaciones al mismo tiempo, solo una obtiene código y pago. Si falla una escritura, no queda nada guardado a medias. Si el pago es incompleto o no hay cupos suficientes, no se confirma la reserva ni se descuentan cupos; cualquier importe recibido se devuelve íntegramente por el medio original, según RN04. En una instalación sin vincular se confirma en SQLite sin red. Con H14 se aplica el criterio de solicitud pendiente hasta la respuesta remota. El indicador de movilización es opcional hasta que el docente lo aclare.
- **H10:** el RUT se encuentra escrito con o sin puntos. En la base el RUT está cifrado, no en texto plano.
- **H11:** con 3 cupos a $20.000, cancelar 1 registra una devolución de $20.000 y deja 2 cupos activos. Una cancelación total pendiente mantiene los cupos hasta que el administrador la aprueba.
- **H12:** con 2 cupos activos de 10, la ocupación es del 20 %. Ingresos netos = pagos − devoluciones.
- **H13:** cada rol ve solo sus opciones. Ningún mensaje muestra SQL, rutas ni datos personales. La vista no contiene SQL. Los mensajes comprensibles y el manejo seguro de errores son obligatorios (RNF10).
- **H14 · Sincronización implementada (#26).** En una instalación vinculada, SQLite guarda la solicitud cifrada. El vendedor consulta la referencia en la opción 4. Sin respuesta definitiva no se acredita una venta, un ingreso ni un descuento de cupos en el equipo. Al recuperar la conexión con la aplicación abierta, se reintenta el mismo código. Si Supabase aprueba la venta se conserva una sola reserva con su pago. Si ya no hay cupos o cambió el precio, se requiere revisión. Ver [prueba de reconexión y reintento](../evidencias/README.md).
- **H15** · Conservar el resultado de instalación del 16/12. La prueba de venta desde un clon limpio se registró el 18/12 en `cd604a6` (#27): 11 min 30 s, sobre la meta de cinco minutos. Medir RNF11 por separado.
- **H16** · El vendedor y el administrador filtran por fecha y cupos. La opción 8 de ventas se probó el 16/12 con resultado aprobado. Al reutilizar un recorrido conserva la venta original y revalida las fechas, los destinos, el guía y el precio de la nueva salida.

## Seguimiento de la entrega

- H09 confirma en SQLite sin red en instalaciones locales. En instalaciones vinculadas, H14 requiere la decisión de Supabase. La sincronización de devoluciones queda fuera de la versión.
- `python main.py` intenta abrir la ventana por defecto. Para usar la alternativa de consola se ejecuta `python main.py --consola`. La opción `--ventana` permite exigir la interfaz gráfica. Los comandos suponen el entorno virtual activo.
- Los días 16 y 17/12 están destinados a integración y ensayo. La defensa y la entrega se planificaron para el 18/12.

## Reuniones de seguimiento

Las reuniones de seguimiento fueron las clases: los viernes hasta el 11/12 y, en la semana de cierre, también el miércoles 16/12 y el jueves 17/12. En cada sesión el docente revisó el avance en GitHub y el equipo se repartió sus observaciones; no hubo reuniones aparte fuera de clase. El **[registro de reuniones](registro_reuniones.md)** detalla, por sesión, la asistencia, los avances de cada integrante, las decisiones y dificultades, los acuerdos y sus evidencias, armado con las bitácoras de IA, las issues y los commits.

| Sesión | Asistencia | Revisión y avance | Acuerdo principal |
|---|---|---|---|
| Viernes 27/11 · C15 | No registrada | Caso y entrevista al cliente | Primero la parte teórica: issues #1 a #10 repartidas por rol |
| Viernes 04/12 · C16 | 3 de 3 | El docente aprobó #3 y #9 y reabrió el resto | Corregir el diseño y empezar el núcleo seguro (H01–H03) |
| Viernes 11/12 · C17 | 3 de 3 | El docente aprobó el backlog y pidió ajustar el diagrama de clases | Completar reservas y pagos, catálogo y precio; Supabase como «Debería» |
| Miércoles 16/12 | No registrada | Integración, ventana por rol y clon limpio | Ventana sobre los servicios existentes y consola completa |
| Jueves 17/12 | No registrada | Acuerdo de mejoras y 120 pruebas aprobadas | RF26–RF31, RN09–RN13 y H17–H20 como cambio de alcance; transporte y guías ampliadas, trabajo futuro |
| Viernes 18/12 | Por confirmar | Primera reserva cronometrada (#27) y prueba con Supabase en un segundo equipo | Mantener el alcance, revisar evidencias y ensayar la defensa (#29) |

### Cierre de los sprints

- **Sprint 1, del 27/11 al 03/12.** Se prepararon los requerimientos, los roles, los modelos y la planificación. Las observaciones de diseño pasaron a revisión. Al 18/12, GitHub registra cerradas #1 a #3 y #5 a #10. Sigue abierta #4, que esperaba esta tabla.
- **Sprint 2, del 04/12 al 10/12.** Se implementaron H01–H03 y se cerró el registro de clientes de H09 (#19). Pasaron al cierre la integración del catálogo y las salidas (H04–H08), la confirmación de reservas de H09, el historial H10 y la interfaz H13. La confirmación con pago (#20) y las issues #13 y #15–#18 se cerraron el 14/12. H16 ya estaba prevista para el cierre. Las fechas de cierre de GitHub son posteriores a la programación de varias funciones.


### Integración histórica del 15/12/2026

Se compara la base anterior `3881279` con el código publicado en `ad9df6f` el 15/12. Las pruebas del equipo y la revisión cruzada se registran por separado.

| Historia | Antes de la integración · `3881279` | Integración publicada · `ad9df6f` |
|---|---|---|
| H04 | Destinos operativos, #13 cerrada | Catálogo por rol y permisos comprobados |
| H05 | Control de agenda sin el menú de alta y listado | Registro y consulta de guías por administrador o superadministrador. La revisión estaba pendiente al 15/12 y se registró el 16/12. |
| H06 | Creación de paquetes y salidas en el servicio | Menú para crear, listar, modificar, retirar, eliminar y programar |
| H07 | Cálculo de precio en CLP probado | Entradas y gastos de $15.000 con margen de 25 % dan $20.000 |
| H08 | Servicio de salidas vigentes | El vendedor consulta la oferta antes de elegir el ID |
| H16 | Reutilización y filtros de vendedor en el servicio | Menú de reutilización y filtros de administrador |

El [README](../../README.md#estado-del-desarrollo) registra la cobertura de H01–H16. La [issue #26](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/26) distingue la venta local de la solicitud pendiente en modo vinculado. Las [evidencias de H14](../evidencias/README.md) documentan la reconexión, el reintento en la función remota y la revisión por cupos o precio. La prioridad «Debería» se mantiene en la planificación.


### Seguimiento actualizado al 17/12/2026

H04 quedó a cargo de Matías, como consta en [`732dd24`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/732dd24). En H05, Matías implementó el registro y listado de guías. Francisco revisó esa parte y documentó la agenda en [#14](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/14#issuecomment-7785234045) y [#31](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/31#issuecomment-7785245440). En H13, Diego coordina la ventana y Matías implementó los menús de catálogo por consola que Francisco revisó en [#30](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/30#issuecomment-7785240783).

RF17 está disponible para ventas y administración. En H07 y H08 se diferencia el total publicado de las tarifas actuales. La [bitácora consolidada](../../bitacora-ia/bitacora_ia.md) reúne diez registros. La [evidencia del 16/12](../../README.md#evidencia-del-16122026) recoge la instalación en `df4f28f` y las 82 pruebas aprobadas con Tk en `73778af`. El tiempo de la primera reserva se midió el 18/12 (#27). Sigue pendiente el ensayo grupal (#29). Las pruebas del 17/12 (100 en `185a648` y 114 en `de3b8c6`) son posteriores al cambio de arranque.
