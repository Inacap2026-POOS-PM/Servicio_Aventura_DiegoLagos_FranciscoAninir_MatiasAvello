# Informe Técnico Grupal · Viajes Aventura

**Servicio Aventura** es la aplicación de escritorio de la agencia **Viajes Aventura**.

**TI3021 · Programación Orientada a Objeto Seguro · Evaluación Sumativa 4 (30 %) · INACAP**
**Docente:** Nilson Guerra · **Entrega:** viernes 18/12/2026 · **Repositorio:** [https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello)

| Integrante | Usuario GitHub | Roles |
|---|---|---|
| Diego Lagos | `diegolagoslagos5-ctrl` | Líder de proyecto · Responsable de calidad |
| Matías Avello | `K1ngScode` | Responsable de seguridad · Responsable de datos |
| Francisco Aniñir | `franciscosan75223-sys` | Responsable de datos · Responsable de calidad |

> Este informe reúne el documento teórico (#10) y el informe técnico grupal (#25). Describe la versión de `main` del 17/12/2026, cuya suite completa de 120 pruebas se aprobó en [`4ed21bb`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/4ed21bb). Las secciones enlazan a los requerimientos, los diagramas, la planificación y las evidencias del repositorio.

## Índice

1. [Introducción](#1-introducción)
2. [Problemática](#2-problemática)
3. [Objetivos](#3-objetivos)
4. [Requerimientos](#4-requerimientos)
5. [Diagramas UML y BPMN](#5-diagramas-uml-y-bpmn)
6. [Planificación ágil](#6-planificación-ágil)
7. [Justificación técnica](#7-justificación-técnica)
8. [Código fuente y aplicación funcional](#8-código-fuente-y-aplicación-funcional)
9. [Uso de inteligencia artificial](#9-uso-de-inteligencia-artificial)
10. [Alcance y trabajo futuro](#10-alcance-y-trabajo-futuro)
11. [Conclusiones](#11-conclusiones)
12. [Anexos](#12-anexos)

## 1. Introducción

Este informe presenta **Servicio Aventura**, la aplicación de escritorio en Python que el equipo desarrolló para la agencia Viajes Aventura como Evaluación Sumativa 4 de TI3021. Reúne el análisis de requerimientos, el modelado con UML y BPMN, la planificación ágil, la justificación técnica, el código con autenticación y persistencia, el uso de inteligencia artificial y el alcance logrado al 18/12/2026.

El trabajo duró cuatro semanas (semanas 15 a 18) y se organizó en dos sprints y una etapa de cierre. El repositorio de GitHub sirvió de registro común: cada tarea es una issue con responsable y criterios de aceptación, cada cambio es un commit que cita su issue, y allí quedaron también las revisiones del docente.

## 2. Problemática

Viajes Aventura vende paquetes turísticos que combinan uno o más destinos y se programan en salidas con fecha, punto de encuentro, guía, precio y cupos. Hoy la agencia depende de un cuaderno, lo que le genera estos problemas:

- **Acceso y control del personal.** Cualquiera puede ver o cambiar los registros, no se sabe qué empleado registró una venta y no hay control de las cuentas ni de lo que cada uno puede hacer.
- **Catálogo y cálculo manual.** No hay un catálogo de destinos con costos y disponibilidad, los recorridos se arman a mano, el precio se calcula a mano y un mismo guía puede quedar asignado a dos salidas que se cruzan.
- **Ventas y cupos.** Se puede vender más cupos de los que hay, los pagos y reservas quedan incompletos y es difícil encontrar una reserva cuando el cliente consulta.
- **Postventa y gestión.** Corregir reservas, cancelar y devolver dinero es difícil, y no hay historial ni información del rendimiento de la agencia.

El sistema reemplaza el cuaderno por una aplicación de escritorio en Python con base de datos. La usan solo los empleados: el **vendedor** atiende a los clientes y registra sus reservas, el **administrador** gestiona el catálogo y el **superadministrador** administra las cuentas. El cliente no tiene cuenta en el sistema.

## 3. Objetivos

### 3.1 Objetivo general

Desarrollar una aplicación de escritorio en Python, orientada a objetos y con base de datos, que permita a Viajes Aventura gestionar sus destinos, paquetes turísticos, salidas y reservas, con acceso seguro para su personal.

### 3.2 Objetivos específicos

1. Identificar y priorizar los requerimientos funcionales, los no funcionales y las reglas del negocio a partir de la problemática y la entrevista con la agencia.
2. Modelar la solución con casos de uso, diagrama de clases, procesos BPMN y modelo relacional, trazables con los requerimientos.
3. Planificar el desarrollo con un enfoque ágil: roles, Product Backlog priorizado con MoSCoW, sprints y carta Gantt.
4. Implementar en Python el catálogo, las ventas y la postventa con persistencia en SQLite y transacciones que impidan vender más cupos de los disponibles.
5. Proteger el acceso y los datos: contraseñas con bcrypt, bloqueo por intentos fallidos, permisos por rol, cifrado de los datos personales y consultas parametrizadas.
6. Verificar el sistema con pruebas automatizadas y registrar de forma crítica el uso de herramientas de inteligencia artificial.

## 4. Requerimientos

Los criterios de aceptación, el origen y el problema que resuelve cada requerimiento están en [docs/requerimientos/](../docs/requerimientos/). Prioridad según MoSCoW.

### 4.1 Requerimientos funcionales (31)

| ID | Requerimiento | Prioridad | Historia | Estado |
|---|---|---|---|---|
| RF01 | El sistema debe permitir a cualquier usuario iniciar sesión con nombre de usuario y contraseña. | Debe | H03 | Implementado |
| RF02 | El sistema debe permitir cerrar la sesión activa. | Debe | H03 | Implementado |
| RF03 | Al iniciar por primera vez, el sistema debe crear una única cuenta de superadministrador en el equipo autorizado y cerrar el alta inicial. Este crea, modifica o desactiva las demás cuentas y les asigna el rol de vendedor o administrador. | Debe | H02 | Implementado |
| RF04 | El sistema debe mostrar a cada usuario solo las funciones que su rol permite. | Debe | H02, H13 | Implementado |
| RF05 | El sistema debe permitir al administrador registrar un destino con nombre, descripción, ubicación, costo de entrada y estado de disponibilidad. | Debe | H04 | Implementado |
| RF06 | El sistema debe permitir al administrador modificar los datos de un destino. | Debe | H04 | Implementado |
| RF07 | El administrador puede retirar un destino del catálogo. La baja bloquea nuevas ventas de las salidas afectadas y conserva el historial. Solo se permite borrarlo físicamente en modo local sin vínculo remoto ni referencias. | Debe | H04 | Implementado |
| RF08 | El sistema debe listar los destinos disponibles. | Debe | H04 | Implementado |
| RF09 | El sistema debe permitir al administrador registrar guías con nombre, contacto y días disponibles. | Debería | H05 | Implementado · alta y listado |
| RF10 | Cada salida debe tener un guía habilitado para sus fechas. El sistema debe impedir que un guía quede asignado a salidas que se solapan. | Debe | H05 | Implementado |
| RF11 | El sistema debe permitir al administrador crear un paquete combinando uno o más destinos. | Debe | H06 | Implementado |
| RF12 | El administrador define para cada salida del paquete las fechas, el punto de encuentro y el cupo máximo. | Debe | H06 | Implementado |
| RF13 | El sistema debe calcular el costo base del paquete sumando los costos de entrada de sus destinos. | Debe | H07 | Implementado |
| RF14 | El sistema debe calcular el precio por persona en pesos chilenos a partir de las entradas, los gastos por pasajero, la parte de gastos fijos y el margen sobre la venta. | Debe | H07 | Implementado |
| RF15 | El administrador puede modificar o retirar paquetes. Solo se permite el borrado físico en modo local sin vínculo remoto y sin salidas ni reservas asociadas. | Debe | H06 | Implementado |
| RF16 | El vendedor debe ver solo salidas publicadas, futuras y con cupos, de paquetes activos con todos sus destinos disponibles. Se muestran recorrido, fecha, cupos libres y precio final por persona. | Debe | H08 | Implementado |
| RF17 | El vendedor y el administrador pueden filtrar las salidas de los paquetes por fecha de inicio y cupos disponibles. | Debería | H16 | Implementado · fecha y cupos |
| RF18 | El administrador debe poder tomar una salida vencida como base, mantener sus destinos y cambiar solo las fechas cuando el resto siga vigente. Antes de publicar, el sistema revalida guía, capacidad y precio. Las ventas anteriores conservan sus datos. | Debe | H16 | Implementado |
| RF19 | El vendedor registra la salida, nombre, apellido, RUT, teléfono y correo del cliente, cantidad de cupos, medio de pago y observaciones. RF19 conserva un indicador de movilización pendiente de aclaración. | Debe | H09 | Implementado · movilización opcional |
| RF20 | Confirmar solo con pago completo y cupos suficientes. La operación registra el pago y la reserva juntos, revalida el saldo y revierte los cambios si falla. | Debe | H09, H14 | Implementado · confirmación según el modo |
| RF21 | La reserva debe conservar la identidad del vendedor que registró la venta. Si interviene otro empleado, se conserva también el responsable de esa operación. | Debe | H09, H14 | Implementado |
| RF22 | El sistema debe permitir buscar una reserva por RUT del cliente o por código de reserva. | Debe | H10 | Implementado |
| RF23 | En modo local el vendedor puede corregir observaciones, cancelar parte de los cupos a petición del cliente o solicitar la cancelación total. El administrador resuelve la total y la parcial pedida con menos de 48 horas de anticipación; si la salida ya comenzó, solo puede rechazar la solicitud. Al aprobar, se liberan los cupos correspondientes y se registra la devolución al medio original. | Debe | H11 | Implementado en SQLite · se corrigen observaciones |
| RF24 | El historial muestra fecha de compra, salida, vendedor y cupos comprados, devueltos y vigentes. Permite filtrar por vendedor o paquete. El administrador consulta por período cupos vendidos, ocupación, devoluciones, ingresos y resultado de las salidas. | Debe | H10, H12 | Implementado · registros locales |
| RF25 | El sistema debe ofrecer una interfaz gráfica de escritorio en Python que muestre a cada usuario las operaciones autorizadas para su rol. | Debe | H13 | Implementada · validada en escritorio el 17/12 |

**Agregados por el equipo el 17/12/2026** (cambio de alcance del equipo, sin aprobación docente):

| ID | Requerimiento | Prioridad | Historia | Estado |
|---|---|---|---|---|
| RF26 | El vendedor registra clientes, los busca por RUT, consulta su historial y actualiza su teléfono y correo. El RUT es único y no se edita; los clientes con historial no se eliminan. | Debería | H17 | Implementado · [`bca613c`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/bca613c) |
| RF27 | Cada salida muestra su estado: disponible, agotada, en curso, finalizada o retirada de venta, derivado de la publicación, el recorrido, la fecha y los cupos. | Debería | H16 | Parcial · estados derivados en [`185a648`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/185a648); borrador, cancelada y estados del paquete quedan como trabajo futuro |
| RF28 | Una venta conserva el precio contratado aunque después cambien los costos o el margen; las devoluciones usan ese precio. | Debería | H07, H11 | Implementado con el precio fijado al publicar la salida; el desglose histórico por destino queda como trabajo futuro |
| RF29 | Desde la gestión de reservas se ve y se guarda en TXT el comprobante interno de una reserva confirmada, con sus cancelaciones aprobadas y devoluciones, sin RUT, teléfono, correo ni costos internos. | Debería | H19 | Implementado · [`bca613c`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/bca613c) |
| RF30 | Cada usuario consulta sus datos y cambia su contraseña validando la actual, la nueva y la confirmación, sin cambiar su rol. | Debería | H20 | Implementado · [`bca613c`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/bca613c) |
| RF31 | En modo vinculado el vendedor consulta el estado de sus solicitudes pendientes. | Debería | H14 | Implementado (H14) |

Ajustes del 17/12 a requerimientos existentes: RF17 suma en la ventana los filtros por destino y precio máximo; RF23 exige aprobación administrativa para la cancelación parcial pedida con menos de 48 horas de anticipación; RF24 suma «Mis ventas» y la actividad por vendedor según la fecha de compra; RF25 suma Clientes, Mis ventas, Actividad de vendedores y Mi perfil. El detalle está en los [requerimientos funcionales](../docs/requerimientos/01_requerimientos_funcionales.md).

### 4.2 Requerimientos no funcionales (12)

| ID | Prioridad | Categoría | Requisito |
|---|---|---|---|
| RNF01 | Debe | Seguridad | Al crear o cambiar una contraseña, generar una sal aleatoria nueva con bcrypt y guardar el hash resultante en el registro del usuario. |
| RNF02 | Debe | Seguridad | Aplicar la política del informe al crear o cambiar la clave. Se exigen al menos ocho caracteres, con letras y números. |
| RNF03 | Debe | Seguridad | Limitar los intentos de acceso y bloquear temporalmente la cuenta tras tres fallos consecutivos. |
| RNF04 | Debe | Seguridad | Pasar los valores como parámetros en las consultas de lectura y escritura en SQLite y en las operaciones de H14 con Supabase. |
| RNF05 | Debe | Seguridad | Cargar la configuración privada desde el entorno local. El repositorio incluye únicamente nombres de variables y valores de ejemplo. |
| RNF06 | Debe | Seguridad | Verificar permisos también en el servicio que ejecuta la acción. El primer usuario es superadministrador y da de alta a las demás cuentas. |
| RNF07 | Debe | Validación | Validar los datos antes de guardarlos. Revisar dígito del RUT, teléfono, correo, fechas, cantidades y precios. Distinguir capacidad inicial, saldo y costo de entrada. |
| RNF08 | Debe | Persistencia | En modo local confirmar reserva, pago y evento en una transacción. Revalidar cupos. En modo vinculado guardar la solicitud cifrada hasta la decisión de Supabase. |
| RNF09 | Debe | Mantenibilidad | Separar interfaz, servicios de aplicación, dominio y acceso a datos. Mantener coherencia con las clases y relaciones del equipo. |
| RNF10 | Debe | Usabilidad | Mostrar mensajes comprensibles ante fallos y tiempos de espera. Capturar excepciones específicas, resolver el fallo o propagarlo y registrar solo información depurada. |
| RNF11 | Debería | Rendimiento | Listar, buscar y confirmar localmente en menos de dos segundos en el equipo de demostración. En modo vinculado, sincronizar fuera de la interacción. |
| RNF12 | Debe | Calidad | Mantener el proyecto en Git con instrucciones de ejecución y un registro del apoyo de IA y de la validación realizada por el equipo. |

### 4.3 Reglas de negocio (13)

| ID | Regla | Relacionado con |
|---|---|---|
| RN01 | Costo base del paquete = suma de los costos de entrada de sus destinos (por ejemplo, Mina de Lota + un museo). | RF13 |
| RN02 | El precio por persona cubre las entradas y los gastos previstos. Para un margen sobre el precio de venta, dividir el costo unitario por (1 − margen). Redondear al peso. El precio incluye la suma de las entradas al publicar la salida. Las tarifas actuales se muestran como referencia y no modifican esa suma. Antes de confirmar, el vendedor le muestra al cliente el detalle con la entrada de cada destino y el precio final. | RF14 |
| RN03 | Cupos libres de una salida = capacidad − cupos vendidos vigentes. Los cupos vendidos vigentes son los confirmados menos las cantidades de cancelaciones aprobadas. El saldo mínimo es cero. | RF16, RF20 |
| RN04 | Una reserva únicamente podrá confirmarse cuando existan cupos suficientes y el cliente haya realizado el pago completo. Si dos clientes solicitan el último cupo, tendrá prioridad quien confirme primero su compra. Las reservas no confirmadas no descontarán cupos. Si se recibió dinero, se devuelve íntegramente por el medio original. | RF20 |
| RN05 | Una cancelación aprobada libera solo los cupos devueltos. El sistema registra el reembolso al precio unitario original y por el mismo medio de pago. Una solicitud pendiente conserva los cupos activos. | RF23 |
| RN06 | Solo se ofrecen salidas publicadas, futuras, con cupos libres, paquete activo y todos sus destinos disponibles. Retirar un destino conserva el historial y bloquea las nuevas ventas del recorrido. | RF07, RF16, RF18 |
| RN07 | Cada salida tiene un guía habilitado. No puede haber dos asignaciones simultáneas para el mismo guía. | RF10 |
| RN08 | El cliente compra por medio de un vendedor. La venta queda ligada a quien la registró y el cliente puede recibir atención de otro agente autorizado. | RF19, RF21 |

**Agregadas por el equipo el 17/12/2026** (cambio de alcance del equipo, sin aprobación docente):

| ID | Regla | Relacionado con |
|---|---|---|
| RN09 | Reutilizar una salida o un recorrido no altera las reservas ni los recorridos anteriores. | RF18 |
| RN10 | El transporte se incluye en el precio de la salida. | RF19 |
| RN11 | Una venta conserva el precio contratado; las devoluciones usan ese precio. | RF28, RF23 |
| RN12 | El RUT del cliente es único y no se edita libremente. | RF26 |
| RN13 | Solo hay comprobante de reservas confirmadas, cancelaciones aprobadas y devoluciones registradas; nunca de solicitudes pendientes. | RF29 |

### 4.4 De la problemática a los requerimientos

Cada grupo de problemas de la sección 2 tiene requerimientos que lo resuelven y pruebas automatizadas que lo comprueban.

| Problema | Requerimientos y reglas que lo resuelven | Cómo se comprueba |
|---|---|---|
| Acceso y control del personal | RF01–RF04, RF21, RF30 · RNF01–RNF03, RNF06 | `test_acceso`: bloqueo de 5 minutos al tercer fallo, aviso genérico, un vendedor no puede crear administradores y la sesión vencida exige volver a entrar. Cada reserva guarda al vendedor que la registró. |
| Catálogo y cálculo manual | RF05–RF18, RF27 · RN01, RN02, RN06, RN07, RN09 | `test_precio`: $20.000 por persona con entradas de $12.000, gastos de $3.000 y margen del 25 %. `test_paquetes_salidas`: un guía no puede tener salidas que se cruzan. `test_destinos`: un destino con referencias se retira, no se borra. |
| Ventas y cupos | RF19–RF22, RF26, RF28, RF29, RF31 · RN03, RN04, RN08, RN12, RN13 · RNF07, RNF08 | `test_concurrencia`: de dos vendedores que compiten por el último cupo, solo uno lo obtiene. `test_rollback`: un fallo al registrar el pago no deja nada guardado. `test_cifrado`: el RUT se guarda cifrado y se encuentra con o sin puntos. |
| Postventa y gestión | RF23, RF24 · RN05, RN11 | `test_postventa`: cancelar 1 de 3 cupos de $20.000 devuelve $20.000 por el mismo medio; la total queda pendiente con los cupos vigentes; la ocupación del reporte baja al 20 %; la parcial con menos de 48 horas requiere aprobación y nada se aprueba después del inicio. |

## 5. Diagramas UML y BPMN

Los diagramas están escritos en Mermaid y GitHub los dibuja al abrir cada archivo.

| Diagrama | Qué muestra | Archivo |
|---|---|---|
| Casos de uso (UML) | Qué puede hacer cada rol: superadministrador, administrador y vendedor | [01_casos_de_uso.md](../docs/diagramas/01_casos_de_uso.md) |
| Clases (UML) | Dominio (`Persona` y sus subclases `Usuario`, `Cliente` y `Guia`; destinos, paquetes, salidas, reservas, pagos, cancelaciones), servicios, repositorios y la capa de presentación | [02_diagrama_de_clases.md](../docs/diagramas/02_diagrama_de_clases.md) |
| BPMN · gestión de paquetes | Desde crear el paquete con sus destinos hasta publicar una salida con guía y precio | [03_gestion_de_paquetes_bpmn.md](../docs/diagramas/03_gestion_de_paquetes_bpmn.md) |
| BPMN · reserva y pago | Desde la consulta del cliente hasta la reserva confirmada con pago completo | [04_reserva_y_pago_bpmn.md](../docs/diagramas/04_reserva_y_pago_bpmn.md) |
| Modelo relacional | Tablas de SQLite, claves y restricciones | [05_modelo_relacional.md](../docs/diagramas/05_modelo_relacional.md) |
| BPMN · cancelación y devolución | Desde la petición del cliente hasta la devolución o el rechazo, con la regla de 48 horas y la aprobación del administrador | [06_cancelacion_y_devolucion_bpmn.md](../docs/diagramas/06_cancelacion_y_devolucion_bpmn.md) |

La [matriz de trazabilidad](../docs/trazabilidad_y_revision.md) une cada requerimiento con su caso de uso, su proceso BPMN, la clase o método que lo implementa, la tabla donde se guarda y su historia del backlog.

Las imágenes siguientes se generaron el 17/12/2026 (la de cancelación y la carta Gantt, el 18/12) a partir del Mermaid de cada archivo; si alguna difiere, vale el archivo del repositorio. En el Word se pueden ampliar para leer los detalles.

### 5.1 Casos de uso

![Diagrama de casos de uso](imagenes/01_casos_de_uso.png)

![Generalización entre actores: el superadministrador hereda del administrador](imagenes/01b_generalizacion_actores.png)

### 5.2 Diagrama de clases

![Clases del dominio](imagenes/02a_clases_dominio.png)

![Servicios, repositorios e infraestructura](imagenes/02b_clases_servicios.png)

![Jerarquía de excepciones](imagenes/02c_clases_excepciones.png)

![Capa de presentación: ventana gráfica](imagenes/02d_clases_presentacion.png)

### 5.3 Procesos BPMN

![BPMN: creación de un paquete y su salida](imagenes/03_bpmn_gestion_paquetes.png)

![BPMN: reserva y pago completo](imagenes/04_bpmn_reserva_pago.png)

![BPMN: cancelación y devolución](imagenes/07_bpmn_cancelacion_devolucion.png)

### 5.4 Modelo relacional

![Modelo relacional de SQLite](imagenes/05_modelo_relacional.png)

## 6. Planificación ágil

### 6.1 Roles y responsabilidades

| Rol | Se hace cargo de | No significa que… |
|---|---|---|
| **Líder de proyecto** | Plazos, reparto de tareas y comunicación del equipo. | Decida solo: los acuerdos se toman en equipo. |
| **Responsable de datos** | Modelo de datos, base de datos (SQLite y Supabase) y repositorios. | Sea el único que escribe SQL. |
| **Responsable de seguridad** | Hash de contraseñas con bcrypt y sal, manejo de secretos (`.env`), validación de datos, consultas parametrizadas y cifrado de datos personales. | Los demás no revisen seguridad: todos la revisan. |
| **Responsable de calidad** | Que el sistema corra, que se pruebe y que se documente (README, pruebas de aceptación, registro del uso de IA). | Sea quien arregla todo al final. |

**Equivalencia con Scrum.** El docente cumplió el papel de **Product Owner** en representación de la agencia: presentó el caso, aprobó el backlog el 11/12 y fijó las prioridades (Supabase como «Debería» el 04/12; búsqueda, cancelación y menú por rol primero en #33). Diego, como líder de proyecto, hizo de **Scrum Master**: mantuvo el backlog, la carta Gantt y las issues y coordinó las sesiones de seguimiento. Los tres integrantes formaron el **equipo de desarrollo**.

Detalle de la equivalencia, la revisión cruzada y el trabajo en GitHub en [roles.md](../docs/planificacion/roles.md).

### 6.2 Cómo organizamos el trabajo

El orden del proyecto siguió las dependencias entre las partes del sistema: no se puede vender sin salidas, no hay salidas sin paquetes ni destinos, y ninguna operación es segura sin cuentas y permisos. Por eso el trabajo avanzó en este orden:

1. **Análisis y diseño (Sprint 1, del 27/11 al 03/12).** Con la guía y la entrevista de la clase del 27/11 se escribieron los requerimientos. Con ellos se dibujaron los casos de uso, los BPMN, las clases y el modelo relacional, y se definieron los roles, el backlog y la carta Gantt. El docente revisó esta parte el 04/12.
2. **Núcleo seguro (Sprint 2, del 04/12 al 10/12).** Primero la base SQLite, las cuentas y el inicio de sesión con bcrypt y bloqueo (H01–H03), porque todo lo demás depende de saber quién opera y con qué permisos. En paralelo, los destinos (H04) y el registro de clientes (H09).
3. **Catálogo y ventas (del 11/12 al 15/12).** Guías, paquetes, salidas y precio (H05–H07); después, las salidas que se pueden vender (H08) y la reserva con pago completo (H09). Los datos de ejemplo (#27) permitieron probar las reservas sin esperar a que el catálogo estuviera terminado.
4. **Postventa, reportes e interfaz (del 14/12 al 17/12).** Búsqueda e historial (H10), cancelaciones y devoluciones (H11), reportes (H12), la ventana por rol (H13) y la sincronización opcional con Supabase (H14).
5. **Pruebas, documentación y ampliación (del 16/12 al 18/12).** Pruebas de aceptación, README, bitácora de IA y este informe (H15). El 17/12 el equipo agregó H17–H20 como cambio de alcance.

**Prioridades.** Las historias se clasificaron con MoSCoW: primero las «Debe», que forman el núcleo, y las «Debería» solo con el núcleo terminado. Las revisiones del docente ajustaron el plan: el 04/12 la entrega y las defensas pasaron al 18/12 y la sincronización con Supabase (H14) bajó a «Debería»; el 11/12 recomendó hacer de H05 solo lo obligatorio, dejar H16 para el final y probar con datos de ejemplo; el 14/12 pidió priorizar la búsqueda, la cancelación y el menú por rol (#33).

**Seguimiento.** Cada historia tiene su issue con responsable, hito y criterios de aceptación, y se cierra con la evidencia de sus pruebas. El seguimiento se hizo en las clases de los viernes 27/11, 04/12 y 11/12 y en las del 16 y 17/12, y el docente revisó el avance en GitHub el 04, el 11 y el 14/12. El detalle de cada sesión está en el [registro de reuniones](../docs/planificacion/registro_reuniones.md).

### 6.3 Product Backlog

Cada historia tiene el formato «como [rol] quiero [acción] para [beneficio]», sus criterios de aceptación, un responsable y un sprint. Las historias completas están en [backlog_y_sprints.md](../docs/planificacion/backlog_y_sprints.md).

| Historia | Descripción | Requerimientos | Estado | Sprint | Responsable | Prioridad |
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
| H14 | Como vendedor de una agencia vinculada a Supabase, quiero guardar una solicitud de reserva cuando no haya conexión y consultar su resultado al recuperarla, para atender al cliente sin duplicar pagos ni comprometer cupos antes de la confirmación. | RF20, RF21, RN03, RN04, RN08, RNF08, RNF10 | Implementada en modo vinculado. [Evidencias de la prueba remota](../docs/evidencias/README.md) | Cierre | Matías | Debería |
| H15 | Como equipo quiero un README con instrucciones de ejecución, pruebas de aceptación y un registro del uso de IA para que la entrega se pueda repetir y defender. | RNF11, RNF12 | Parcial · instalación comprobada y primera venta cronometrada (11 min 30 s, #27). Faltan la revisión final y el ensayo. | 2 y Cierre | Diego (todos aportan) | Debe · RNF12, Debería · RNF11 |
| H16 | Como administrador quiero filtrar salidas por fecha y cupos, y reutilizar un recorrido anterior para programar otra salida. | RF17, RF18 | Implementada | Cierre | Francisco | Debe · RF18, Debería · RF17 |

**Historias agregadas por el equipo el 17/12/2026** (cambio de alcance del equipo, sin aprobación docente):

| Historia | Descripción | Requerimientos | Estado | Sprint | Responsable | Prioridad |
|---|---|---|---|---|---|---|
| H17 | Como vendedor quiero consultar la ficha y el historial de un cliente y actualizar su contacto. | RF26, RN12 | Implementada · [`bca613c`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/bca613c) | Cierre | Diego | Debería |
| H18 | Como vendedor quiero ver mis ventas del período, y como administrador la actividad de cada vendedor. | RF24 | Implementada · [`f323cdf`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/f323cdf) | Cierre | Diego | Debería |
| H19 | Como vendedor quiero ver y guardar en TXT el comprobante de una reserva. | RF29, RN13 | Implementada · [`bca613c`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/bca613c) | Cierre | Diego | Debería |
| H20 | Como usuario quiero ver mis datos y cambiar mi contraseña. | RF30 | Implementada · [`bca613c`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/bca613c) | Cierre | Diego | Debería |

### 6.4 Sprints y carta Gantt

| Iteración | Fechas | Objetivo |
|---|---|---|
| Sprint 1 | 27/11 al 03/12 | Organización y diseño: requerimientos, roles, diagramas y planificación |
| Sprint 2 | 04/12 al 10/12 | Núcleo: base SQLite, cuentas, inicio de sesión con hash y bloqueo, registro de clientes |
| Cierre | 11/12 al 18/12 | Catálogo, ventas, postventa, reportes, interfaz por rol, pruebas, informe y defensa |

El [backlog](../docs/planificacion/backlog_y_sprints.md) tiene el Sprint Backlog de cada iteración: qué se planificó, qué se terminó dentro del sprint y qué pasó a la siguiente etapa. En el Sprint 2 se terminaron el acceso seguro (H01–H03) y el registro de clientes; los destinos, la reserva con pago y la ventana pasaron al cierre. La [carta Gantt](../docs/planificacion/carta_gantt.md) recoge las fechas previstas, el entregable de cada actividad y el avance. El [backlog](../docs/planificacion/backlog_y_sprints.md#reuniones-de-seguimiento) conserva el cierre de los dos sprints y el resumen de las sesiones de clase; el [registro de reuniones](../docs/planificacion/registro_reuniones.md) las detalla con las bitácoras de IA, las issues y los commits. Matías confirmó la asistencia de los tres integrantes el 04/12 y el 11/12. Los [roles](../docs/planificacion/roles.md) distinguen quién implementó cada parte y quién la revisó.

![Carta Gantt del proyecto](imagenes/06_carta_gantt.png)

### 6.5 Reuniones de seguimiento

Las reuniones de seguimiento fueron las clases: los viernes hasta el 11/12 y, en la semana de cierre, también el miércoles 16/12 y el jueves 17/12. En cada sesión el docente revisó el avance en GitHub y el equipo se repartió sus observaciones; el trabajo entre sesiones fue individual y consta en las bitácoras de IA. El [registro de reuniones](../docs/planificacion/registro_reuniones.md) detalla los avances de cada integrante, las decisiones, los acuerdos y sus evidencias.

| Sesión | Asistencia | Revisión y avance | Acuerdo principal |
|---|---|---|---|
| Viernes 27/11 · C15 | No registrada | Caso y entrevista al cliente | Primero la parte teórica: issues #1 a #10 repartidas por rol |
| Viernes 04/12 · C16 | 3 de 3 | El docente aprobó #3 y #9 y reabrió el resto | Corregir el diseño y empezar el núcleo seguro (H01–H03) |
| Viernes 11/12 · C17 | 3 de 3 | El docente aprobó el backlog y pidió ajustar el diagrama de clases | Completar reservas y pagos, catálogo y precio; Supabase como «Debería» |
| Miércoles 16/12 | No registrada | Integración, ventana por rol y clon limpio | Ventana sobre los servicios existentes y consola completa |
| Jueves 17/12 | No registrada | Acuerdo de mejoras y 120 pruebas aprobadas | RF26–RF31, RN09–RN13 y H17–H20 como cambio de alcance; transporte y guías ampliadas, trabajo futuro |
| Viernes 18/12 | Por confirmar | Primera reserva cronometrada (#27) y prueba con Supabase en un segundo equipo | Mantener el alcance, revisar evidencias y ensayar la defensa (#29) |

## 7. Justificación técnica

| Decisión | Por qué |
|---|---|
| Python con programación orientada a objetos en capas: presentación → aplicación → dominio, con infraestructura aparte | Cada capa tiene una sola responsabilidad. Los permisos se revisan en los servicios de `aplicacion/`, no en las pantallas: aunque alguien abra una opción que no le corresponde, el servicio la rechaza. |
| Herencia y polimorfismo en `Persona` | `Usuario`, `Cliente` y `Guia` comparten la validación de nombre, teléfono y correo. `etiqueta_persona()` llama a `tipo()` sin saber qué subclase recibe. |
| SQLite como base obligatoria | Funciona sin internet y sin servidor. Con claves foráneas y transacciones, `BEGIN IMMEDIATE` revalida los cupos dentro de la misma transacción que guarda la reserva y el pago: si dos vendedores compiten por el último cupo, solo uno lo obtiene. Si algo falla, se revierte todo. |
| Supabase como sincronización opcional («Debería») | Así lo recomendó la revisión docente del 04/12. Las operaciones remotas usan funciones RPC con permisos restringidos y la aplicación no necesita la clave administrativa. En modo vinculado la venta se confirma cuando Supabase la acepta. |
| Solo el personal tiene cuenta; el cliente se registra sin cuenta | La guía pide que los usuarios se registren y autentiquen. Quienes usan el sistema son los empleados: el superadministrador crea sus cuentas (RF03) y cada uno se autentica con usuario y contraseña. El cliente no opera el sistema; el vendedor lo registra con su RUT validado y sus datos cifrados (RF19). Así no existe un registro abierto a cualquiera. |
| bcrypt con sal y factor 12 para las contraseñas | Es lento a propósito, lo que encarece los ataques de fuerza bruta. Dos cuentas con la misma contraseña tienen hashes distintos. |
| Bloqueo de 5 minutos al tercer intento y aviso genérico | Frena los intentos repetidos. El mismo aviso para usuario inexistente, clave incorrecta o cuenta bloqueada impide averiguar qué usuarios existen. Para un usuario inexistente se compara igual un hash, así la respuesta tarda lo mismo. La cuenta regresiva de la ventana cuenta solo los intentos de esa ejecución, igual para cualquier nombre, así tampoco revela qué cuentas están bloqueadas. |
| Fernet (`cryptography`) para los datos personales e índice HMAC-SHA256 para buscar | El RUT, el nombre, el teléfono y el correo se guardan cifrados. Para buscar un RUT se compara su índice HMAC, nunca el texto plano. |
| Consultas parametrizadas y validación en el dominio | Un nombre como `x'); DROP TABLE destino;--` se guarda como dato y no altera la base. RUT con dígito verificador, teléfono chileno y correo se validan antes de guardar. |
| Mensajes de error centralizados (RNF10) | El usuario ve el texto de `ErrorAgencia`, nunca SQL, rutas ni trazas. Los fallos técnicos quedan en un registro local. |
| Ventana de escritorio y consola | Al iniciar, la aplicación intenta abrir CustomTkinter y, si el entorno gráfico no está disponible, utiliza la consola. Ambas interfaces reutilizan los servicios y la autorización por rol. El vendedor puede registrar una venta en ambas interfaces. |
| Librerías de PyPI con versiones acotadas | `bcrypt`, `cryptography`, `python-dotenv`, `httpx` y `customtkinter`, declaradas en `requirements.txt`. Los secretos se guardan en `.env`, que no entra al repositorio. |
| Pruebas con `unittest`, SQLite temporal y reloj inyectado | Cada prueba usa una base nueva y nunca la del equipo. El reloj inyectado permite probar el bloqueo de 5 minutos sin esperar. |

### 7.1 Evaluación de seguridad con apoyo de IA

El equipo revisó los riesgos de seguridad del sistema en cuatro frentes: el acceso del personal, los datos personales, las entradas y las ventas, y los secretos de la conexión remota. Cada riesgo tiene un control en el código y una prueba o evidencia que lo comprueba. La última columna indica qué aportó la IA y cómo lo validó el equipo, según las [bitácoras](../bitacora-ia/bitacora_ia.md).

| Riesgo | Control implementado | Prueba o evidencia | Aporte de la IA y validación del equipo |
|---|---|---|---|
| Adivinar contraseñas por fuerza bruta | bcrypt con sal y factor 12, bloqueo de 5 minutos al tercer fallo y claves de 8 caracteres con letras y números | `test_acceso`: bloqueo al tercer fallo y claves débiles. `test_cifrado`: hashes distintos para la misma clave | Matías revisó con IA el acceso y las consultas de H01–H03 y ejecutó 15 pruebas en un entorno virtual ([parte 2](../bitacora-ia/bitacora_matias_parte_2.md)). La issue #32 pidió las pruebas de bloqueo, hash, cifrado e inyección porque ninguna las cubría. |
| Averiguar qué cuentas existen | Un solo aviso para usuario inexistente, clave incorrecta o cuenta bloqueada; hash neutro que iguala el tiempo de respuesta | `test_acceso`: aviso genérico y aviso de bloqueo que no revela cuentas | Francisco detectó que la cuenta regresiva revelaba las cuentas bloqueadas. Con apoyo de IA se corrigió y se agregó la prueba en `4ed21bb`; la suite completa (120) se volvió a aprobar ([Diego, parte 4](../bitacora-ia/bitacora_diego_parte_4.md)). |
| Usar funciones de otro rol | Permisos revisados en los servicios y no solo en la pantalla; la sesión vence tras 15 minutos de inactividad | `test_acceso`: un vendedor no crea administradores y la sesión vence. `test_destinos` y `test_ventana`: permisos y menú por rol | La ventana se programó con IA sobre los servicios existentes, así la autorización sigue en un solo lugar; se validó con los tres roles en escritorio ([Diego, parte 3](../bitacora-ia/bitacora_diego_parte_3.md)). |
| Exposición de datos personales | RUT, nombre, teléfono y correo cifrados con Fernet; búsqueda del RUT por índice HMAC; el comprobante no muestra RUT, teléfono ni correo | `test_cifrado`, `test_guias` y `test_solicitudes`: RUT, contacto del guía y solicitud pendiente guardados cifrados | Matías descartó agregar datos personales innecesarios a `Usuario` y usó `dataclass(frozen=True, repr=False)` en `Guia` para que sus datos no aparezcan al imprimir el objeto ([parte 3](../bitacora-ia/bitacora_matias_parte_3.md)). |
| Inyección SQL y datos inválidos | Consultas parametrizadas; validación de RUT, teléfono, correo, fechas y montos en el dominio; la capa de presentación no contiene SQL | `test_cifrado`: texto con comillas guardado como dato y RUT o correo inválidos rechazados. `test_ventana`: la presentación no contiene SQL | La revisión asistida de Matías ajustó la creación de tablas a la sintaxis de SQLite y revisó que las consultas fueran parametrizadas ([parte 2](../bitacora-ia/bitacora_matias_parte_2.md)). |
| Vender dos veces el último cupo o dejar ventas a medias | `BEGIN IMMEDIATE` revalida los cupos y guarda reserva y pago en una sola transacción; un fallo revierte todo; los reintentos usan el mismo código | `test_concurrencia`, `test_rollback` y `test_idempotencia` | Matías distinguió con IA el reintento de una venta de una venta nueva, para no duplicar pagos ([parte 3](../bitacora-ia/bitacora_matias_parte_3.md)). |
| Filtrar secretos o credenciales de la base remota | Cada instalación genera sus claves en un `.env` con permisos 0600 que no entra a Git; Supabase se usa con la clave publicable, RLS y funciones RPC con `search_path` vacío; TLS verificado y renovación de la sesión ante un 401 | `.gitignore`, `test_http_401` (3 pruebas) y las [evidencias de H14](../docs/evidencias/README.md) | Matías mantuvo REST sobre HTTPS en vez de una conexión directa a PostgreSQL, para no distribuir credenciales administrativas ([parte 3](../bitacora-ia/bitacora_matias_parte_3.md)). |

**Riesgos que quedan.** Quien obtenga el `.env` y la base de un equipo puede leer sus datos: por eso el `.env` queda fuera del repositorio y con permisos solo para su dueño. En modo vinculado se rechazan las cancelaciones para que SQLite y Supabase no queden distintos. El rendimiento (RNF11) no se ha medido en el equipo de la demostración.

## 8. Código fuente y aplicación funcional

### 8.1 Estructura principal

| Carpeta | Contenido |
|---|---|
| `dominio/` | Entidades y validaciones: `Persona`, `Usuario`, `Cliente`, `Guia`, `Destino`, `Paquete`, `Salida`, `Reserva`, `Pago`, `Cancelacion`, `Devolucion` |
| `aplicacion/` | Servicios con la autorización por rol: acceso, usuarios, clientes, catálogo, reservas, cancelaciones y reportes |
| `infraestructura/` | Repositorios con consultas parametrizadas, `Seguridad` (bcrypt, Fernet, HMAC) y la conexión con Supabase |
| `sqlite/` | Conexión, `esquema_local.sql` y `sincronizacion_local.sql` |
| `presentacion/` | Consola por rol y ventana gráfica |
| `tests/` | 120 métodos de prueba en la versión actual, aprobados el 17/12/2026 en `4ed21bb`. |
| `supabase/sql/` | Seis scripts de instalación y funciones remotas |
| `scripts/datos_ejemplo.py` | Preparación de una demostración repetible |
| `docs/` | Requerimientos, planificación, diagramas y evidencias |
| `bitacora-ia/` | Registro de decisiones y comprobaciones |
| `Informe/` | Informe técnico grupal |
| `main.py` y `requirements.txt` | Inicio de la aplicación y dependencias |

[Ver la estructura del proyecto](../README.md#estructura-del-proyecto).

### 8.2 Cómo se ejecuta

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py --configurar   # crea la cuenta inicial (superadministrador)
.\.venv\Scripts\python.exe main.py                # ventana predeterminada con alternativa de consola
.\.venv\Scripts\python.exe main.py --consola      # menús para registrar clientes y ventas
.\.venv\Scripts\python.exe main.py --ventana      # exige la interfaz gráfica
```

Los pasos completos, la configuración de Supabase y la solución de problemas están en el [README](../README.md#cómo-ejecutar).

### 8.3 Autenticación y persistencia

- **Autenticación:** `ServicioAcceso.iniciar_sesion()` verifica el hash bcrypt, cuenta los fallos y bloquea la cuenta 5 minutos al tercero. La sesión vence tras 15 minutos de inactividad y cada operación protegida la vuelve a exigir.
- **Persistencia:** SQLite guarda cuentas, clientes, destinos, guías, paquetes, salidas, reservas, pagos, cancelaciones y devoluciones ([modelo relacional](../docs/diagramas/05_modelo_relacional.md)).
- **Indicador de conexión.** La barra superior de la ventana muestra el estado de la conexión: «Modo local» en una instalación sin Supabase; en modo vinculado, si Supabase responde, si hay una sincronización en curso o pendiente, o si no hay conexión. Al pasar el cursor muestra la hora del último envío confirmado y las reservas pendientes. Solo lee el estado del sincronizador en memoria y no abre conexiones (`presentacion/indicador_conexion.py`, 14 pruebas).
- **Operaciones por rol.** El superadministrador gestiona cuentas. Administración mantiene el catálogo, registra y lista guías, programa salidas y consulta reportes. Ventas registra clientes, confirma pagos completos y consulta reservas. En modo local también gestiona cambios y cancelaciones de cupos.

### 8.4 Pruebas y evidencias

El 16/12/2026 se registraron 82 pruebas aprobadas con Tk en `73778af`. Se comprobaron bloqueo al tercer intento, hashes distintos para la misma contraseña, RUT cifrado y encontrado con o sin puntos, texto con comillas guardado como dato, un solo cupo vendido ante dos confirmaciones simultáneas, reversión completa ante un fallo, precio de $20.000 por persona con entradas de $12.000, gastos de $3.000 y margen del 25 %, y menú distinto por rol en la ventana. El 17/12/2026 se aprobaron las 100 pruebas de `185a648`, que cubren la ampliación (clientes, comprobante, perfil, 48 horas, reportes de ventas, filtros y estados de salida), las 114 de `de3b8c6`, que suma el indicador de conexión, las 119 de `98903f6`, que suma los plazos de cancelación, y las 120 de `4ed21bb`, que suma la prueba del aviso de bloqueo. El resultado de cada criterio, con fecha y commit, está en la [tabla de aceptación](../README.md#aceptación-por-criterio) del README, y las capturas en [docs/evidencias](../docs/evidencias/README.md).

La instalación desde un clon limpio se documentó para `df4f28f`. El 18/12/2026 se cronometró la primera reserva desde un clon nuevo de `cd604a6` (#27): 11 min 30 s, por encima de la meta de cinco minutos. La aplicación no registró errores; el tiempo se fue en el clonado por internet móvil y en volver a ingresar datos mal escritos en la consola. Las ejecuciones del 17/12 son posteriores al cambio de arranque de `4b05fd2`. La ejecución anterior acredita la versión indicada en su registro.

**Ventana con el diseño final** (17/12/2026, 1100×680, datos ficticios). Las capturas del diseño anterior siguen en las [evidencias](../docs/evidencias/README.md), figuras 22 a 25.

![Inicio de sesión rechazado con el aviso genérico](../docs/evidencias/26-final-inicio-sesion-rechazado.png)

![Superadministrador: inicio con una opción por sección](../docs/evidencias/27-final-inicio-superadministrador.png)

![Superadministrador: cuentas del personal](../docs/evidencias/28-final-superadministrador-cuentas.png)

![Administrador: reporte por período](../docs/evidencias/29-final-administrador-reporte.png)

![Vendedor: salidas disponibles para vender](../docs/evidencias/30-final-vendedor-salidas-disponibles.png)

![Vendedor: comprobante interno de una reserva](../docs/evidencias/31-final-vendedor-comprobante.png)

## 9. Uso de inteligencia artificial

Cada integrante registró en [bitacora-ia/](../bitacora-ia/) para qué usó la IA, qué propuso, qué se aceptó o se descartó y cómo se comprobó. La [bitácora consolidada](../bitacora-ia/bitacora_ia.md) lo resume en una línea por parte. El criterio del equipo fue que la IA propone y el equipo valida: ningún cambio se dio por bueno sin ejecutar las pruebas o revisar el resultado, y varias propuestas se corrigieron o se descartaron (por ejemplo, cerrar issues antes de cumplir sus criterios o reasignar tareas sin acuerdo del equipo).

### 9.1 Herramientas y usos

| Herramienta | Quién la usó | Para qué |
|---|---|---|
| Claude Code y Claude, modelo Claude Opus 5.5 (Anthropic) | Diego y Francisco | Revisar los requerimientos y los diagramas contra el informe base, programar la ventana gráfica y la ampliación del 17/12, revisar la documentación antes de subirla y redactar evidencias. |
| ChatGPT (OpenAI) | Matías | Definir quién registra la reserva, ajustar el esquema a SQLite, revisar el acceso seguro, las consultas parametrizadas, la sincronización y la jerarquía de `Persona`. |
| TurboScribe | Francisco | Transcribir el audio de la entrevista con el cliente para escribir los requerimientos. |

### 9.2 Decisiones y comprobaciones por registro

| Registro | Ajuste realizado o decisión tomada | Cómo se revisó |
|---|---|---|
| [Diego · Parte 1](../bitacora-ia/bitacora_diego_parte_1.md) | Se separó al cliente del personal con acceso y se corrigieron la numeración de los requisitos y las fechas del proyecto. | Seis observaciones registradas en la [matriz](../docs/trazabilidad_y_revision.md) al comparar el informe base con los diagramas y el plan. |
| [Diego · Parte 2](../bitacora-ia/bitacora_diego_parte_2.md) | Se revisaron los responsables y se descartó cerrar tareas antes de comprobar sus criterios. | Creación del superadministrador, inicio de sesión y alta de un vendedor en una copia aislada. |
| [Diego · Parte 3](../bitacora-ia/bitacora_diego_parte_3.md) | La ventana gráfica se programó sobre los servicios existentes, sin rehacer lo ya hecho. | 82 pruebas aprobadas con Tk, clon limpio siguiendo el README y capturas de la ventana real. |
| [Diego · Parte 4](../bitacora-ia/bitacora_diego_parte_4.md) | Diseño final y ampliación del 17/12; se corrigieron la contraseña visible, el RUT sin guion, la hora UTC del comprobante y el aviso de bloqueo que revelaba cuentas. | 120 de 120 pruebas, ventana validada con los tres roles y prueba cronometrada desde un clon nuevo (#27). |
| [Francisco · Parte 1](../bitacora-ia/bitacora_francisco_parte_1.md) | Se separaron las acciones del usuario de los controles de autenticación y se precisó el margen sobre el precio final. | Revisión del Mermaid y ejemplo de RN02: costo de $15.000, margen del 25 % y precio de $20.000. |
| [Francisco · Parte 2](../bitacora-ia/bitacora_francisco_parte_2.md) | Se integraron el cálculo del precio, la agenda y la oferta de salidas; se corrigió un dato de correo en las pruebas. | Pruebas repetidas después de la corrección y comprobaciones de vigencia y disponibilidad. |
| [Francisco · Parte 3](../bitacora-ia/bitacora_francisco_parte_3.md) | Revisión de la ampliación antes de subirla: cifras de pruebas, redacción de la regla de 48 horas y requisitos que faltaban en el informe. | 119 pruebas aprobadas con Tk sobre una copia nueva de `main` (hasta `98903f6`). |
| [Matías · Parte 1](../bitacora-ia/bitacora_matias_parte_1.md) | Se distinguió al vendedor que registra la operación del cliente que compra. | Revisión documental de los casos de uso con una reserva de dos cupos. |
| [Matías · Parte 2](../bitacora-ia/bitacora_matias_parte_2.md) | Se ajustó el esquema a SQLite y se revisaron el acceso y las consultas parametrizadas. | 15 pruebas automatizadas en un entorno virtual para H01–H03. |
| [Matías · Parte 3](../bitacora-ia/bitacora_matias_parte_3.md) | Se distinguió el reintento de una venta nueva y se compartieron validaciones con la jerarquía de `Persona`. | Disputa por el último cupo, reversión de la operación, reintentos y cuatro pruebas de `Persona`. |

### 9.3 Reflexión del equipo

- **Dónde ayudó.** Acortó el paso de la idea al código y a la documentación, y al probar encontró errores que una lectura rápida no ve: el RUT sin guion que llegaba a los servicios, la hora UTC del comprobante mostrada como local o una frase de la regla de 48 horas que se podía leer de dos maneras.
- **Dónde no bastó.** Propuso cerrar issues sin evidencia y reasignar tareas sin acuerdo del equipo, y la documentación llegó a tener cifras de pruebas desactualizadas que la revisión de Francisco corrigió. La transcripción de la entrevista no se contrastó completa con el audio, por lo que los requerimientos se apoyaron también en los apuntes de la clase y en la revisión del docente. Por eso cada cifra del informe cita su commit y su fecha.
- **Cómo se controló.** Nada pasó a `main` sin ejecutar la suite de pruebas o revisar el resultado en la aplicación. Las bitácoras distinguen lo que propuso la IA de lo que decidió cada integrante, y en la defensa cada uno explica qué aceptó, qué descartó y cómo lo verificó.

## 10. Alcance y trabajo futuro

La tabla separa las funciones disponibles de las validaciones y tareas de cierre pendientes.

| Tema | Estado | Motivo |
|---|---|---|
| Ventana gráfica (RF25, H13) | Implementada · validada en escritorio el 17/12 | La ventana permite gestionar cuentas, destinos, guías, paquetes y salidas según el rol. El vendedor registra clientes, filtra salidas, confirma ventas y consulta el historial. En modo local puede corregir observaciones y cancelar cupos. Administración resuelve las solicitudes pendientes (todas las cancelaciones totales y las parciales pedidas con menos de 48 horas de anticipación) y consulta los reportes y la actividad de los vendedores. El vendedor además actualiza el contacto de sus clientes, guarda comprobantes en TXT y consulta sus ventas. Cada usuario cambia su contraseña en «Mi perfil». En modo vinculado el vendedor consulta sus solicitudes. Solo la respuesta de Supabase confirma la venta. |
| Cancelaciones en una instalación vinculada a Supabase (H11) | Fuera | En modo vinculado se rechazan para que SQLite y Supabase no queden distintos. Funcionan en modo local. |
| Sincronización (H14) | Implementada en modo vinculado · Debería | Se documentaron la reconexión, la revalidación de cupos y precio y el reintento de la función remota. El 18/12 se repitió en un segundo equipo con otro proyecto: 12 de 12 comprobaciones. Quedan dos comprobaciones adicionales en Supabase, la pérdida de la respuesta HTTP y dos confirmaciones simultáneas por el último cupo. |
| Rendimiento (RNF11) | Sin medir | Falta medirlo en el equipo de la demostración. |
| Indicador de movilización (RF19) | Opcional | Se mantiene opcional hasta que el docente precise su significado. |
| Revisión cruzada y ensayo (#29) | Parcial | Francisco revisó las guías, los menús y el UML. Queda registrar el ensayo individual de los tres integrantes y las preguntas del equipo. |
| Ampliación del 17/12 (RF26–RF31, RN09–RN13, H17–H20) | Implementada en su mayoría | Clientes, comprobante TXT, Mi perfil, Mis ventas y actividad de vendedores, filtros por destino y precio, regla de 48 horas y estados derivados de las salidas, con sus pruebas aprobadas (120 en la versión final). Es un cambio de alcance del equipo, sin aprobación docente. |
| Transporte por salida y ampliación de guías (RF19, RN10, RF09, RF10) | Trabajo futuro | Cambian tablas que también existen en Supabase y obligarían a cada integrante a volver a ejecutar los scripts SQL de su proyecto; en la víspera de la entrega se priorizó la estabilidad. |
| Cancelación por la agencia, excepciones para salidas iniciadas, comparación de períodos, destinos populares y CSV | Trabajo futuro | No alcanzaron para el 18/12; se priorizó el núcleo obligatorio. |

## 11. Conclusiones

- La aplicación cumple lo que pide la guía: gestiona destinos, paquetes, salidas y reservas, autentica al personal con contraseñas protegidas, valida los datos y guarda todo en SQLite con transacciones. La suite de 120 pruebas automatizadas se aprobó el 17/12/2026.
- Ordenar el trabajo por dependencias y prioridades permitió terminar primero el núcleo y ampliar después: la ventana gráfica y la sincronización con Supabase llegaron cuando las operaciones básicas ya estaban probadas.
- Las revisiones del docente en GitHub corrigieron el enfoque de los modelos, por ejemplo que el BPMN describa el negocio y no la aplicación, y ayudaron a que el código y los diagramas coincidan.
- La inteligencia artificial apoyó la programación y la documentación, pero cada propuesta se revisó y se probó; la bitácora registra lo que se corrigió o descartó.
- Quedan como trabajo futuro el transporte por salida, la ampliación de los guías, la cancelación por la agencia y las demás mejoras de la sección 10.

## 12. Anexos

- Requerimientos completos: [funcionales](../docs/requerimientos/01_requerimientos_funcionales.md) y [no funcionales con reglas de negocio](../docs/requerimientos/02_requerimientos_no_funcionales.md).
- Diagramas: [índice](../docs/diagramas/README.md).
- Planificación: [roles](../docs/planificacion/roles.md), [backlog y sprints](../docs/planificacion/backlog_y_sprints.md) y [carta Gantt](../docs/planificacion/carta_gantt.md).
- [Matriz de trazabilidad](../docs/trazabilidad_y_revision.md).
- [README](../README.md): instalación, seguridad, pruebas y aceptación por criterio.
- [Evidencias](../docs/evidencias/README.md) y [bitácoras de IA](../bitacora-ia/bitacora_ia.md).
