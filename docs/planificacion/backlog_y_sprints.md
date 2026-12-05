# Product Backlog y plan de sprints

**TI3021 · Programación Orientada a Objeto Seguro · ES4** · Criterio 4.1.3

El backlog parte de los requerimientos del informe base (02/12/2026): **RF01–RF25**, **RNF01–RNF12** y las reglas **RN01–RN08**. Las clases son los viernes y la ES4 dura cuatro semanas, de la semana 15 a la 18.

## Reglas del backlog

1. Cada ítem es una historia: *como [rol] quiero [acción] para [beneficio]*.
2. Cada historia tiene criterios de aceptación, o sea, cómo se sabe que está terminada.
3. Cada historia tiene un responsable y un sprint. El responsable responde por la historia, pero cualquiera del equipo puede ayudar.
4. Se prioriza con MoSCoW, igual que en el informe: lo **Debe** va primero y lo **Debería** solo se hace si sobra tiempo.

## Plan de sprints

| Iteración | Fechas | Objetivo | Cierra con |
|---|---|---|---|
| **Sprint 1** · Organización y diseño | vie 27/11 – jue 03/12 | Requerimientos, modelado, roles, backlog y carta Gantt | **C16** (vie 04/12): parte teórica y planificación del Sprint 2 |
| **Sprint 2** · Implementación del núcleo | vie 04/12 – jue 10/12 | Base de datos, acceso seguro, catálogo y reservas funcionando | **C17** (vie 11/12): defensas individuales |
| **Cierre** | vie 11/12 – vie 18/12 | Completar lo pendiente, pruebas de aceptación e Informe Técnico Grupal (hay clases el mié 16/12, el jue 17/12 y el vie 18/12) | **Entrega en el AAI** (vie 18/12, hasta las 23:00) |

Las fechas detalladas y sus dependencias están en la [carta Gantt](carta_gantt.md).

## Sprint Backlog · Sprint 1 (organización y diseño)

| Issue | Tarea | Responsable | Estado |
|---|---|---|---|
| #1 | Requerimientos funcionales | Francisco | Hecho en el informe base (02/12) |
| #2 | Requerimientos no funcionales | Matías | Hecho en el informe base (02/12) |
| #3 | Roles y responsabilidades | Diego | [roles.md](roles.md), en revisión |
| #4 | Product Backlog y plan de sprints | Diego | Este documento, en revisión |
| #5 | Carta Gantt | Diego | [carta_gantt.md](carta_gantt.md), en revisión |
| #6 | Diagrama de casos de uso | Francisco | Hecho en [docs/diagramas](../diagramas/01_casos_de_uso.md) |
| #7 | Diagramas BPMN | Matías | Hecho en [docs/diagramas](../diagramas/README.md) |
| #8 | Diagrama de clases | Francisco | Hecho en [docs/diagramas](../diagramas/02_diagrama_de_clases.md) |
| #9 | Modelo de datos | Matías | Hecho en [docs/diagramas](../diagramas/05_modelo_relacional.md) |
| #10 | Documento consolidado y revisión de calidad | Diego | [Revisión](../trazabilidad_y_revision.md) hecha; el informe integrado sigue en preparación |

## Product Backlog (implementación)

Responsables propuestos según los roles. Se confirman en la C16 (04/12).

| ID | Historia | Requerimientos | Prioridad | Sprint | Responsable |
|---|---|---|---|---|---|
| H01 | Como equipo quiero la base SQLite con todas las tablas y sus repositorios para guardar los datos del sistema. | RNF04, RNF08, RNF09 | Debe | 2 | Matías |
| H02 | Como superadministrador quiero crear, modificar y desactivar cuentas de vendedor y de administrador para controlar quién usa el sistema. | RF03, RF04, RNF06 | Debe | 2 | Matías |
| H03 | Como usuario quiero iniciar y cerrar sesión con mi contraseña para que nadie más opere con mi cuenta. | RF01, RF02, RNF01–RNF03 | Debe | 2 | Matías |
| H04 | Como administrador quiero registrar, modificar, retirar y listar destinos para mantener el catálogo al día. | RF05–RF08 | Debe | 2 | Francisco |
| H05 | Como administrador quiero registrar guías y que el sistema impida asignar un guía a dos salidas que se cruzan. | RF09, RF10, RN07 | Debe | 2 | Francisco |
| H06 | Como administrador quiero crear un paquete con uno o más destinos y programar sus salidas con fechas, punto de encuentro, guía y cupos. | RF11, RF12, RF15 | Debe | 2 | Francisco |
| H07 | Como administrador quiero que el sistema calcule el precio por persona en pesos para no hacerlo a mano. | RF13, RF14, RN01, RN02 | Debe | 2 | Francisco |
| H08 | Como vendedor quiero ver solo las salidas vigentes con cupos y su precio final para ofrecer lo que realmente se puede vender. | RF16, RN03, RN06 | Debe | 2 | Francisco |
| H09 | Como vendedor quiero registrar al cliente y confirmar la reserva con pago completo para asegurar sus cupos. | RF19–RF21, RN03, RN04, RN08, RNF07, RNF08 | Debe | 2 | Matías |
| H10 | Como vendedor quiero buscar una reserva por RUT o por código y ver el historial para atender consultas de los clientes. | RF22, RF24 | Debe | 2 | Diego |
| H11 | Como vendedor quiero modificar una reserva, cancelar parte de los cupos o pedir la cancelación total, y como administrador quiero resolverla. | RF23, RN05 | Debe | Cierre | Diego |
| H12 | Como administrador quiero ver por período los cupos vendidos, la ocupación, las devoluciones y los ingresos para conocer el rendimiento de la agencia. | RF24 | Debe | Cierre | Diego |
| H13 | Como usuario quiero una interfaz de escritorio que me muestre solo las opciones de mi rol. | RF25, RF04, RNF10 | Debe | 2 y Cierre | Diego |
| H14 | Como agencia quiero que una venta hecha sin conexión llegue a Supabase una sola vez cuando vuelva la red. | RNF08 (sección 5.1 del informe) | Debería | Cierre | Matías |
| H15 | Como equipo quiero un README con instrucciones de ejecución, pruebas de aceptación y un registro del uso de IA para que la entrega se pueda repetir y defender. | RNF11, RNF12 | Debe | 2 y Cierre | Diego (todos aportan) |
| H16 | Como administrador quiero filtrar paquetes por fecha y cupos, y reutilizar un recorrido anterior para programar otra salida. | RF17, RF18 | Debería | Cierre | Francisco |

**Cobertura:** las 16 historias cubren RF01 a RF25. RNF03, RNF10 y RNF11 son **Debería** dentro de sus historias: si falta tiempo, se dejan para el final.

**Orden dentro del Sprint 2:** primero H01, porque todo lo demás guarda datos. Después, en paralelo, H02–H03 (Matías), H04–H07 (Francisco) y H13 (Diego). Al final H08, H09 y H10, que necesitan el catálogo y el login.

## Criterios de aceptación

Salen de las columnas "Cómo se verificará" del informe base. Cada prueba se registra con el resultado observado y la versión del código.

- **H01:** las tablas del modelo relacional se crean desde `sqlite/esquema_local.sql`. Ninguna consulta arma SQL concatenando texto: un apellido con apóstrofo se guarda y se recupera completo.
- **H02:** el primer usuario creado es superadministrador. Un vendedor que intenta crear un administrador recibe un rechazo, también en el servicio y no solo en la pantalla.
- **H03:** dos cuentas con la misma contraseña tienen hashes distintos. Una clave de menos de 8 caracteres o sin números se rechaza. Al tercer fallo la cuenta se bloquea 5 minutos (Debería). Tras cerrar sesión hay que volver a autenticarse.
- **H04:** un destino que usa un paquete no se puede eliminar, solo retirar. El listado muestra solo los disponibles.
- **H05:** asignar un guía a dos salidas con fechas que se cruzan se rechaza.
- **H06:** un paquete sin destinos no se guarda. Fechas invertidas o un cupo de cero se rechazan.
- **H07:** con entradas de $12.000, gastos de $3.000 y margen del 25 %, el precio es **$20.000** por persona.
- **H08:** una salida agotada, vencida o ya iniciada no aparece para vender, pero sí en el historial.
- **H09:** un RUT con dígito verificador incorrecto o un correo mal formado se rechazan. Con un solo cupo y dos confirmaciones al mismo tiempo, solo una obtiene código y pago. Si falla una escritura, no queda nada guardado a medias. El indicador de movilización es opcional hasta que el docente lo aclare.
- **H10:** el RUT se encuentra escrito con o sin puntos. En la base el RUT está cifrado, no en texto plano.
- **H11:** con 3 cupos a $20.000, cancelar 1 registra una devolución de $20.000 y deja 2 cupos activos. Una cancelación total pendiente mantiene los cupos hasta que el administrador la aprueba.
- **H12:** con 2 cupos activos de 10, la ocupación es del 20 %. Ingresos netos = pagos − devoluciones.
- **H13:** cada rol ve solo sus opciones. Ningún mensaje muestra SQL, rutas ni datos personales. La vista no contiene SQL.
- **H14:** sin red, la venta se confirma con el mensaje "Reserva confirmada. Se enviará a la agencia cuando vuelva la conexión.". Al reconectar y reintentar con el mismo ID, queda una sola reserva y un solo pago en Supabase.
- **H15:** otro integrante clona el repositorio, sigue el README y la aplicación arranca. El `.env` real no está en el repositorio.
- **H16:** al reutilizar un recorrido, las salidas y reservas anteriores no cambian.

## Riesgos del plan

- El Sprint 2 dura una semana y tiene 11 historias. Si al miércoles 09/12 algo no avanza, se baja al Cierre y lo **Debería** se deja fuera.
- Las defensas de la C17 piden explicar seguridad y persistencia, así que H01, H03 y H09 deben estar funcionando antes del 11/12.

## Reuniones de seguimiento

Se hace una reunión cada viernes en clase y una corta a mitad de semana si hace falta. El líder anota cada reunión aquí:

| Fecha | Asistentes | Avances | Bloqueos | Acuerdos |
|---|---|---|---|---|
| 04/12 (C16) | | | | |
