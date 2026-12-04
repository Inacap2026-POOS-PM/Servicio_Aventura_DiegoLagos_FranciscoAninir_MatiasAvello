# Requerimientos funcionales

**Proyecto:** Viajes Aventura · TI3021 · Programación Orientada a Objeto Seguro · ES4  
**Fuente:** Informe integrado RN02, informe base del 2 de diciembre de 2026 (secciones 2–4 y 6–7).  
**Responsable:** Francisco Aniñir · [Issue #1](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/1) · Criterio ES4 4.1.1

Se conservan los 25 identificadores y los cinco módulos del levantamiento. El equipo considera obligatorias la reutilización de paquetes y la interfaz de escritorio. Así, 23 requerimientos tienen prioridad Debe y dos tienen prioridad Debería (RF09 y RF17).

«Debe» identifica una condición obligatoria del proyecto. «Debería» identifica una mejora importante que puede programarse después del flujo principal. La columna Origen distingue el caso de la guía, la entrevista y los acuerdos de diseño del equipo.

Los criterios de aceptación y la relación individual con la problemática se detallan para responder a la revisión docente del 4 de diciembre. Son pruebas previstas, no resultados de ejecución. Las historias H corresponden al backlog existente.

## 1. Usuarios y autenticación

| ID | Requerimiento | Prioridad (MoSCoW) | Origen | Problema que resuelve | Criterio de aceptación verificable | Historia |
| --- | --- | --- | --- | --- | --- | --- |
| RF01 | El sistema debe permitir a cualquier usuario iniciar sesión con nombre de usuario y contraseña. | Debe | Caso | Acceso no autorizado a los registros de la agencia. | Con una cuenta activa de cada rol, iniciar sesión con credenciales válidas y verificar el acceso correspondiente. Repetir con una contraseña incorrecta y comprobar que no se concede acceso. | H03 |
| RF02 | El sistema debe permitir cerrar la sesión activa. | Debe | Caso | Uso de cuentas con sesiones abandonadas. | Cerrar sesión desde cada rol; intentar abrir una función protegida y comprobar que exige autenticarse nuevamente. | H03 |
| RF03 | Al iniciar por primera vez, el sistema debe crear una única cuenta de superadministrador en el equipo autorizado y cerrar el alta inicial. Este crea, modifica o desactiva las demás cuentas y les asigna el rol de vendedor o administrador. | Debe | Entrevista + equipo | Falta de control de las cuentas de los empleados. | En una instalación nueva, crear el superadministrador y comprobar que no puede repetirse el alta inicial. Desde esa cuenta crear un vendedor y un administrador, modificar una cuenta y desactivarla; verificar los cambios y que una cuenta desactivada no inicia sesión. | H02 |
| RF04 | El sistema debe mostrar a cada usuario solo las funciones que su rol permite. | Debe | Entrevista | Acceso de empleados a acciones fuera de sus responsabilidades. | Entrar con cada uno de los tres roles y comprobar las funciones visibles según sus permisos; intentar una acción restringida, como crear un administrador desde una cuenta de vendedor, y verificar el rechazo. | H02, H13 |

## 2. Destinos

| ID | Requerimiento | Prioridad (MoSCoW) | Origen | Problema que resuelve | Criterio de aceptación verificable | Historia |
| --- | --- | --- | --- | --- | --- | --- |
| RF05 | El sistema debe permitir al administrador registrar un destino con nombre, descripción, ubicación, costo de entrada y estado de disponibilidad. | Debe | Caso + Entrevista | Falta de un catálogo de destinos con costos y disponibilidad. | Registrar como administrador un destino con nombre, descripción, ubicación, costo de entrada y disponibilidad; volver a consultarlo y comprobar que se conservaron todos los campos. | H04 |
| RF06 | El sistema debe permitir al administrador modificar los datos de un destino. | Debe | Caso | Información de destinos desactualizada. | Modificar la descripción, ubicación, costo de entrada o disponibilidad de un destino existente y comprobar que se muestran los valores actualizados. | H04 |
| RF07 | El administrador puede retirar un destino del catálogo. Solo puede eliminarlo si ningún paquete o registro histórico lo utiliza. | Debe | Caso + equipo | Necesidad de retirar destinos sin perder información histórica. | Retirar un destino utilizado por un paquete y verificar que deja de ofrecerse y permanece en el historial; intentar eliminarlo físicamente y comprobar el rechazo. Eliminar otro sin referencias y comprobar que ya no existe. | H04 |
| RF08 | El sistema debe listar los destinos disponibles. | Debe | Caso | Dificultad para conocer los destinos que pueden ofrecerse. | Registrar un destino disponible y otro no disponible; consultar el listado de disponibles y verificar que solo aparece el primero. | H04 |

## 3. Guías

| ID | Requerimiento | Prioridad (MoSCoW) | Origen | Problema que resuelve | Criterio de aceptación verificable | Historia |
| --- | --- | --- | --- | --- | --- | --- |
| RF09 | El sistema debe permitir al administrador registrar guías con nombre, contacto y días disponibles. | Debería | Entrevista | Falta de información de contacto y disponibilidad de los guías. | Registrar un guía con nombre, contacto y días disponibles; consultarlo y verificar que se conservaron los datos. | H05 |
| RF10 | Cada salida debe tener un guía habilitado para sus fechas. El sistema debe impedir que un guía quede asignado a salidas que se solapan. | Debe | Entrevista | Asignaciones incompatibles de un mismo guía. | Asignar un guía habilitado a una salida; intentar asignarlo a otra que se solapa y verificar el rechazo. Programar otra salida en fechas libres y verificar que se permite si el guía está habilitado. | H05 |

## 4. Paquetes turísticos

| ID | Requerimiento | Prioridad (MoSCoW) | Origen | Problema que resuelve | Criterio de aceptación verificable | Historia |
| --- | --- | --- | --- | --- | --- | --- |
| RF11 | El sistema debe permitir al administrador crear un paquete combinando uno o más destinos. | Debe | Caso | Preparación manual de recorridos turísticos. | Crear un paquete con dos destinos y comprobar que ambos quedan asociados. Intentar crear uno sin destinos y verificar que se rechaza. | H06 |
| RF12 | El administrador define para cada salida del paquete las fechas, el punto de encuentro y el cupo máximo. | Debe | Caso + Entrevista | Falta de control de fechas, encuentro y capacidad. | Programar una salida con fechas válidas, punto de encuentro y cupo máximo positivo; consultar los datos guardados. Intentar fechas invertidas o capacidad cero y verificar el rechazo. | H06 |
| RF13 | El sistema debe calcular el costo base del paquete sumando los costos de entrada de sus destinos. | Debe | Caso + Entrevista | Cálculo manual de los costos de entrada. | Crear un paquete con dos destinos cuyas entradas son $5.000 y $7.000; verificar que el costo base es $12.000 CLP. | H07 |
| RF14 | El sistema debe calcular el precio por persona en pesos chilenos a partir de las entradas, los gastos por pasajero, la parte de gastos fijos y el margen sobre la venta. | Debe | Entrevista + equipo | Cálculo manual del precio y falta de claridad en los cobros. | Con entradas de $12.000, gastos por pasajero de $2.000, gastos fijos de $10.000 distribuidos entre 10 pasajeros previstos y margen del 25 %, verificar un precio de $20.000 CLP por persona. Comprobar que se muestra el detalle de entradas y el precio final antes de confirmar. | H07 |
| RF15 | El administrador puede modificar o retirar paquetes. La eliminación física se permite únicamente si no existen salidas ni reservas que deban conservarse. | Debe | Caso + equipo | Necesidad de actualizar paquetes sin perder ventas anteriores. | Modificar un paquete y comprobar los cambios; retirar uno y verificar que deja de ofrecerse. Intentar eliminar un paquete con salidas o reservas históricas y comprobar el rechazo; eliminar uno sin referencias que deban conservarse. | H06 |
| RF16 | El vendedor debe ver las salidas publicadas que aún no comenzaron y tienen cupos. Se muestran recorrido, fecha, cupos libres y precio final por persona. | Debe | Caso + Entrevista | Dificultad para conocer la oferta y los cupos disponibles. | Preparar una salida publicada futura con cupos, otra agotada y otra iniciada o vencida; verificar que el vendedor solo ve la primera, con recorrido, fecha, cupos libres y precio final por persona. | H08 |
| RF17 | El sistema debe permitir filtrar paquetes por fecha y por cupos disponibles. | Debería | Entrevista | Búsqueda manual de paquetes según las necesidades del cliente. | Preparar salidas disponibles con fechas y saldos distintos; aplicar filtros por fecha y cupos requeridos y comprobar que los resultados cumplen ambos filtros. | H16 |
| RF18 | El administrador debe poder tomar un paquete vencido como base, mantener sus destinos y cambiar solo las fechas cuando el resto siga vigente. Antes de publicar, el sistema revalida guía, capacidad y precio. Las ventas anteriores conservan sus datos. | Debe | Entrevista + equipo | Trabajo repetido al volver a ofrecer recorridos anteriores. | Tomar un paquete vencido como base y programar nuevas fechas conservando sus destinos y demás condiciones vigentes. Comprobar la revalidación de guía, capacidad y precio, y verificar que las reservas anteriores no cambian. | H16 |

## 5. Reservas e interfaz de atención

| ID | Requerimiento | Prioridad (MoSCoW) | Origen | Problema que resuelve | Criterio de aceptación verificable | Historia |
| --- | --- | --- | --- | --- | --- | --- |
| RF19 | El vendedor registra la salida, nombre, apellido, RUT, teléfono y correo del cliente, cantidad de cupos, medio de pago y observaciones. RF19 conserva un indicador de movilización pendiente de aclaración. | Debe | Entrevista + equipo | Registro manual e incompleto de los datos de las reservas. | Como vendedor, seleccionar una salida y registrar nombre, apellido, RUT, teléfono, correo, cantidad de cupos, medio de pago y observaciones. Verificar que se aceptan datos válidos y se rechazan datos obligatorios inválidos. Comprobar que omitir el indicador de movilización no impide reservar mientras siga pendiente de aclaración. | H09 |
| RF20 | Confirmar solo con pago completo y cupos suficientes. La operación registra el pago y la reserva juntos, revalida el saldo y revierte los cambios si falla. | Debe | Entrevista + equipo | Sobreventa y registros de pagos o reservas incompletos. | Confirmar una reserva con pago completo y cupos suficientes; verificar reserva, pago y saldo. Intentar con pago incompleto o cupos insuficientes y verificar que no se confirma. Con un último cupo y dos solicitudes concurrentes en la misma base, solo una debe confirmarse; ante un fallo previo al commit, no deben quedar cambios parciales. | H09, H14 |
| RF21 | La reserva debe conservar la identidad del vendedor que registró la venta. Si interviene otro empleado, se conserva también el responsable de esa operación. | Debe | Entrevista + equipo | Falta de identificación del empleado que registró o atendió una venta. | Registrar una reserva con un vendedor y efectuar una operación posterior autorizada con otro; verificar que se conserva el vendedor original y se identifica al responsable de la nueva operación. | H09 |
| RF22 | El sistema debe permitir buscar una reserva por RUT del cliente o por código de reserva. | Debe | Entrevista | Dificultad para recuperar una reserva ante una consulta. | Buscar una reserva existente por su código y por el RUT del cliente, con y sin puntos; verificar que se encuentra la misma reserva. Buscar un valor inexistente y comprobar que se informa que no hay resultados. | H10 |
| RF23 | El vendedor puede corregir datos permitidos, cancelar parte de los cupos a petición del cliente o solicitar la cancelación total. El administrador resuelve la total. Al aprobar, se liberan los cupos correspondientes y se registra la devolución al medio original. | Debe | Entrevista + equipo | Dificultad para corregir reservas y gestionar cancelaciones y devoluciones. | Corregir un dato permitido. En una reserva de tres cupos a $20.000, cancelar uno y comprobar que quedan dos activos, se libera un cupo y se registra $20.000 de devolución al medio original. Solicitar la cancelación de los dos restantes; comprobar que permanecen activos hasta que el administrador apruebe y que entonces se liberan y se registra la devolución correspondiente. | H11 |
| RF24 | El historial muestra fecha de compra, salida, vendedor y cupos comprados, devueltos y vigentes. Permite filtrar por vendedor o paquete. El administrador consulta por período cupos vendidos, ocupación, devoluciones, ingresos y resultado de las salidas. | Debe | Caso + equipo | Falta de historial y de información sobre el rendimiento de la agencia. | Consultar una reserva con cupos comprados, devueltos y vigentes; comprobar fecha de compra, salida y vendedor. Aplicar filtros por vendedor y paquete. Como administrador, consultar un período con datos conocidos y contrastar cupos vendidos, ocupación, devoluciones, ingresos y resultado de las salidas con los registros. | H10, H12 |
| RF25 | El sistema ofrecerá a los tres roles una interfaz gráfica de escritorio en Python. La propuesta del equipo utiliza CustomTkinter. | Debe | Entrevista + equipo | Dependencia del cuaderno y falta de una interfaz de atención organizada. | Ejecutar la aplicación gráfica de escritorio en Python con cada rol y comprobar que sus funciones autorizadas pueden utilizarse desde la interfaz y que no se muestran opciones restringidas. | H13 |

La expresión «se mueve o no se mueve» se anotó en la entrevista. El significado del indicador de movilización queda pendiente de confirmación con el docente. Hasta entonces, el campo es opcional y no condiciona la reserva.

## 6. Consistencia y seguimiento

- 25 RF: 23 Debe (Must) y 2 Debería (Should: RF09 y RF17). No se asignan prioridades Could o Won’t en esta versión.
- Se mantienen los identificadores RF01–RF25 sin guion, tal como se usan en el informe y el backlog.
- RF18 conserva la prioridad Debe del informe. La historia H16 del backlog actual agrupa RF17 y RF18 como Debería; se requiere coordinación con el responsable del backlog para distinguir ambas prioridades.
- El registro de guías (RF09) conserva su prioridad Debería; la disponibilidad y asignación de un guía por salida (RF10) sigue siendo obligatoria.
- Los pagos y devoluciones se registran internamente, sin pasarela externa. El cliente no tiene una cuenta de acceso.
- Los criterios de aceptación se verificarán durante la implementación con datos de prueba, registrando resultado, evidencia y versión del código.

**Documentos relacionados:** [RNF y reglas de negocio](02_requerimientos_no_funcionales.md) · [Backlog](../planificacion/backlog_y_sprints.md) · [Trazabilidad](../trazabilidad_y_revision.md).
