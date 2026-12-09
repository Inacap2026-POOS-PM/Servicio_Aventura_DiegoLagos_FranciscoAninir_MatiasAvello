# Product Backlog y plan de sprints

**TI3021 · Programación Orientada a Objeto Seguro · ES4** · Criterio 4.1.3

El backlog parte de los requerimientos del informe base (02/12/2026), actualizados según la retroalimentación docente: **RF01–RF25**, **RNF01–RNF12** y las reglas **RN01–RN08**. Las clases son los viernes y la ES4 dura cuatro semanas, de la semana 15 a la 18.

## Reglas del backlog

1. Cada ítem es una historia: *como [rol] quiero [acción] para [beneficio]*.
2. Cada historia tiene criterios de aceptación, o sea, cómo se sabe que está terminada.
3. Cada historia tiene un responsable y un sprint. El responsable responde por la historia, pero cualquiera del equipo puede ayudar.
4. Se prioriza con MoSCoW, igual que en el informe: lo **Debe** va primero y lo **Debería** solo se hace si sobra tiempo. Cuando una historia reúne requisitos de distinta prioridad, se distingue la parte obligatoria de la mejora.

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
| #1 | Requerimientos funcionales | Francisco | [RF01–RF25 publicados](../requerimientos/01_requerimientos_funcionales.md), pendientes de revisión docente |
| #2 | Requerimientos no funcionales | Matías | [RNF01–RNF12 y RN01–RN08](../requerimientos/02_requerimientos_no_funcionales.md), pendientes de revisión docente |
| #3 | Roles y responsabilidades | Diego | [roles.md](roles.md), en revisión |
| #4 | Product Backlog y plan de sprints | Diego | Este documento, actualizado según retroalimentación; pendiente de revisión docente |
| #5 | Carta Gantt | Diego | [carta_gantt.md](carta_gantt.md), actualizada al nuevo calendario (09/12); sigue abierta hasta terminar el trabajo |
| #6 | Diagrama de casos de uso | Francisco | [Casos de uso](../diagramas/01_casos_de_uso.md), pendiente de correcciones docentes |
| #7 | Diagramas BPMN | Matías | [Gestión de paquetes](../diagramas/03_gestion_de_paquetes_bpmn.md) y [reserva y pago](../diagramas/04_reserva_y_pago_bpmn.md), corregidos; pendientes de revisión docente |
| #8 | Diagrama de clases | Francisco | [Diagrama de clases](../diagramas/02_diagrama_de_clases.md), pendiente de correcciones docentes |
| #9 | Modelo de datos | Matías | [Modelo relacional](../diagramas/05_modelo_relacional.md), aprobado; revisar coherencia si cambian las clases |
| #10 | Documento consolidado y revisión de calidad | Diego | [Revisión](../trazabilidad_y_revision.md), pendiente de actualización y consolidación final |

## Product Backlog (implementación)

Responsables propuestos según los roles. Se confirman en la C16 (04/12).

| ID | Historia | Requerimientos | Prioridad | Sprint | Responsable |
|---|---|---|---|---|---|
| H01 | Como equipo quiero la base SQLite con todas las tablas y sus repositorios para guardar los datos del sistema. | RNF04, RNF08, RNF09 | Debe | 2 | Matías |
| H02 | Como superadministrador quiero crear, modificar y desactivar cuentas de vendedor y de administrador para controlar quién usa el sistema. | RF03, RF04, RNF06 | Debe | 2 | Matías |
| H03 | Como usuario quiero iniciar y cerrar sesión con mi contraseña para que nadie más opere con mi cuenta. | RF01, RF02, RNF01–RNF03 | Debe | 2 | Matías |
| H04 | Como administrador quiero registrar, modificar, retirar y listar destinos para mantener el catálogo al día. | RF05–RF08 | Debe | 2 | Francisco |
| H05 | Como administrador quiero registrar guías y que el sistema impida asignar un guía a dos salidas que se cruzan para organizar las asignaciones y evitar viajes sin un guía disponible. | RF09, RF10, RN07 | Debe (RF10 y RN07); Debería (RF09) | 2 | Francisco |
| H06 | Como administrador quiero crear un paquete con uno o más destinos y programar sus salidas con fechas, punto de encuentro, guía y cupos para ofrecer viajes organizados con condiciones claras y capacidad definida. | RF11, RF12, RF15 | Debe | 2 | Francisco |
| H07 | Como administrador quiero que el sistema calcule el precio por persona en pesos para evitar errores de cálculo manual, cubrir los costos y aplicar el margen de ganancia acordado. | RF13, RF14, RN01, RN02 | Debe | 2 | Francisco |
| H08 | Como vendedor quiero ver solo las salidas vigentes con cupos y su precio final para ofrecer lo que realmente se puede vender. | RF16, RN03, RN06 | Debe | 2 | Francisco |
| H09 | Como vendedor quiero registrar al cliente y confirmar la reserva con pago completo para asegurar sus cupos. | RF19–RF21, RN03, RN04, RN08, RNF07, RNF08 | Debe | 2 | Matías |
| H10 | Como vendedor quiero buscar una reserva por RUT o por código y ver el historial para atender consultas de los clientes. | RF22, RF24 | Debe | 2 | Diego |
| H11 | Como vendedor quiero modificar una reserva, cancelar parte de los cupos o pedir la cancelación total, y como administrador quiero resolverla, para atender las solicitudes del cliente y mantener el control de los cupos y las devoluciones. | RF23, RN05 | Debe | Cierre | Diego |
| H12 | Como administrador quiero ver por período los cupos vendidos, la ocupación, las devoluciones y los ingresos para conocer el rendimiento de la agencia. | RF24 | Debe | Cierre | Diego |
| H13 | Como usuario quiero una interfaz de escritorio que me muestre solo las opciones de mi rol para realizar mis funciones de forma clara, segura y sin acceder a operaciones no autorizadas. | RF25, RF04, RNF10 | Debe | 2 y Cierre | Diego |
| H14 | Como agencia quiero que una venta hecha sin conexión llegue a Supabase una sola vez cuando vuelva la red para mantener una copia sincronizada sin duplicar las operaciones. | RNF08 (sección 5.1 del informe) | Debería | Cierre | Matías |
| H15 | Como equipo quiero un README con instrucciones de ejecución, pruebas de aceptación y un registro del uso de IA para que la entrega se pueda repetir y defender. | RNF11, RNF12 | Debe (RNF12); Debería (RNF11) | 2 y Cierre | Diego (todos aportan) |
| H16 | Como administrador quiero filtrar paquetes por fecha y cupos, y reutilizar un recorrido anterior para programar otra salida. | RF17, RF18 | Debe (RF18); Debería (RF17) | Cierre | Francisco |

**Cobertura:** las 16 historias cubren RF01 a RF25. RNF03 (bloqueo de cuenta) y RNF10 (mensajes seguros y manejo de errores) son **Debe**; RNF11 (rendimiento) es **Debería**. RF09 y RF17 son Debería; RF10 y RF18 son Debe. La sincronización H14 es Debería, mientras que RNF08 conserva Debe para las transacciones y la integridad local. Los controles de seguridad e integridad de la sincronización se exigen si se implementa H14.

**Orden dentro del Sprint 2:** primero H01, porque todo lo demás guarda datos. Después, en paralelo, H02–H03 (Matías), H04–H07 (Francisco) y H13 (Diego). Al final H08, H09 y H10, que necesitan el catálogo y el login. Se prioriza el núcleo local (SQLite, acceso seguro, catálogo y reservas) antes de las mejoras opcionales.

## Criterios de aceptación

Salen de las columnas "Cómo se verificará" del informe y de los requerimientos actualizados. Cada prueba se registra con el resultado observado y la versión del código. Los criterios son pruebas previstas, no resultados de ejecución.

- **H01:** las tablas del modelo relacional se crean desde `sqlite/esquema_local.sql`. Ninguna consulta arma SQL concatenando texto: un apellido con apóstrofo se guarda y se recupera completo. La base SQLite permite operar sin conexión a internet.
- **H02:** el primer usuario creado es superadministrador. Un vendedor que intenta crear un administrador recibe un rechazo, también en el servicio y no solo en la pantalla.
- **H03:** dos cuentas con la misma contraseña tienen hashes distintos. Una clave de menos de 8 caracteres o sin números se rechaza. Al tercer fallo la cuenta se bloquea 5 minutos (Debe). Una contraseña válida durante el bloqueo no permite iniciar sesión. Tras cerrar sesión hay que volver a autenticarse.
- **H04:** un destino que usa un paquete no se puede eliminar, solo retirar. El listado muestra solo los disponibles.
- **H05:** asignar un guía a dos salidas con fechas que se cruzan se rechaza (Debe). Si se implementa el registro de guías (RF09, Debería), comprobar que se conservan el nombre, contacto y días disponibles.
- **H06:** un paquete sin destinos no se guarda. Fechas invertidas o un cupo de cero se rechazan.
- **H07:** con entradas de $12.000, gastos de $3.000 y margen del 25 %, el precio es **$20.000** por persona.
- **H08:** una salida agotada, vencida o ya iniciada no aparece para vender, pero sí en el historial.
- **H09:** un RUT con dígito verificador incorrecto o un correo mal formado se rechazan. Con un solo cupo y dos confirmaciones al mismo tiempo, solo una obtiene código y pago. Si falla una escritura, no queda nada guardado a medias. Si el pago es incompleto o no hay cupos suficientes, no se confirma la reserva ni se descuentan cupos; cualquier importe recibido se devuelve íntegramente por el medio original, según RN04. Comprobar que la reserva puede confirmarse localmente sin depender de Supabase. El indicador de movilización es opcional hasta que el docente lo aclare.
- **H10:** el RUT se encuentra escrito con o sin puntos. En la base el RUT está cifrado, no en texto plano.
- **H11:** con 3 cupos a $20.000, cancelar 1 registra una devolución de $20.000 y deja 2 cupos activos. Una cancelación total pendiente mantiene los cupos hasta que el administrador la aprueba.
- **H12:** con 2 cupos activos de 10, la ocupación es del 20 %. Ingresos netos = pagos − devoluciones.
- **H13:** cada rol ve solo sus opciones. Ningún mensaje muestra SQL, rutas ni datos personales. La vista no contiene SQL. Los mensajes comprensibles y el manejo seguro de errores son obligatorios (RNF10).
- **H14 (Debería):** si se implementa, sin red la venta se confirma en SQLite con el mensaje "Reserva confirmada en el equipo. Se enviará cuando vuelva la conexión.". Al reconectar y reintentar con el mismo ID, queda una sola reserva y un solo pago en Supabase. Verificar también que los cambios de catálogo y las devoluciones pendientes se replican una sola vez. Si H14 no se implementa, las operaciones locales siguen funcionando y no se promete ningún envío.
- **H15:** otro integrante clona el repositorio, sigue el README y la aplicación arranca. El `.env` real no está en el repositorio. Si se aborda RNF11 (Debería), medir que listar, buscar y confirmar localmente cumplen el objetivo de menos de dos segundos según el protocolo de pruebas del RNF11.
- **H16:** al reutilizar un recorrido (RF18, Debe), las salidas y reservas anteriores no cambian y se revisan guía, capacidad y precio antes de publicar. Si se implementan los filtros (RF17, Debería), comprobar que las salidas resultantes cumplen la fecha y los cupos solicitados.

## Riesgos del plan

- El Sprint 2 dura una semana e incluye H01–H10 y el inicio de H13 y H15. Si al miércoles 09/12 algo no avanza, se baja al Cierre y lo **Debería** se deja fuera antes de comprometer el núcleo obligatorio.
- El viernes 11/12 (C17) es una sesión de trabajo y revisión de avance. H01–H03 ya funcionan (Matías, 06/12). Para esa fecha deben verse también el login gráfico con menú por rol (H13), los destinos (H04) y el registro de clientes (primera parte de H09); la meta detallada está en la carta Gantt. Las defensas individuales y la entrega del informe y código serán el viernes 18/12.
- La sincronización H14 no condiciona la entrega ni el funcionamiento de SQLite. Se implementará solo después de asegurar el núcleo y las funciones obligatorias.

## Reuniones de seguimiento

Se hace una reunión cada viernes en clase y una corta a mitad de semana si hace falta. El líder anota cada reunión aquí:

| Fecha | Asistentes | Avances | Bloqueos | Acuerdos |
|---|---|---|---|---|
| 04/12 (C16) | | | | |
