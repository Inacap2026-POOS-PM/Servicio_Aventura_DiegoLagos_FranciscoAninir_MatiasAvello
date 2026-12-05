# Requerimientos no funcionales y reglas de negocio

**Proyecto:** Viajes Aventura · TI3021 · Programación Orientada a Objeto Seguro · ES4  
**Fuente:** Informe integrado de Viajes Aventura (secciones 5, 5.1, 6 y 8.4).  
**Responsable:** Matías Avello · [Issue #2](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/2) · Criterio ES4 4.1.1

## 1. Requerimientos no funcionales

Los 12 requisitos indican prioridad, trazabilidad, riesgo y criterio de aceptación. El bloqueo por intentos fallidos y los mensajes seguros son obligatorios para el equipo. Las comprobaciones se ejecutarán sobre la aplicación implementada. Se conservan 11 requisitos con prioridad Debe (Must) y uno Debería (Should: RNF11). Los criterios de verificación son pruebas previstas, no resultados de ejecución.

| ID | Prioridad | Categoría | Trazabilidad | Requisito | Cómo se verificará | Riesgo |
| --- | --- | --- | --- | --- | --- | --- |
| RNF01 | Debe | Seguridad | RF01, RF03 | Al crear o cambiar una contraseña, generar una sal aleatoria nueva con bcrypt y guardar el hash resultante en el registro del usuario. | Crear dos cuentas de prueba con igual contraseña. Comparar los hashes, comprobar que difieren y verificar que solo la contraseña correcta permite entrar. | Lectura y reutilización de las claves de empleados. |
| RNF02 | Debe | Seguridad | RF01, RF03 | Aplicar la política del informe al crear o cambiar la clave. Se exigen al menos ocho caracteres, con letras y números. | Intentar guardar una clave corta y otra sin números. Luego guardar una conforme y comprobar la autenticación. | Acceso mediante claves que incumplen la política acordada. |
| RNF03 | Debe | Seguridad | RF01 | Limitar los intentos de acceso y bloquear temporalmente la cuenta tras tres fallos consecutivos. | Como criterio de prueba, al tercer fallo se bloquea por cinco minutos. Una clave correcta durante el bloqueo tampoco permite entrar. Tras vencer el plazo debe funcionar. | Adivinación repetida de credenciales. |
| RNF04 | Debe | Seguridad | RF05–RF08, RF19, RF22 | Pasar los valores como parámetros en las consultas de lectura y escritura en SQLite y, si se implementa H14, también en Supabase. | Revisar las consultas. Guardar un cliente cuyo apellido incluya un apóstrofo y consultar la reserva por su código. El apellido debe recuperarse completo. | Alteración de consultas y pérdida de integridad. |
| RNF05 | Debe | Seguridad | RF01, RF19 | Cargar la configuración privada desde el entorno local. El repositorio incluye únicamente nombres de variables y valores de ejemplo. | Revisar archivos versionados y mensajes de arranque. Quitar una variable requerida y comprobar que el aviso indica cómo continuar sin mostrar su valor. | Exposición de credenciales o claves de protección. |
| RNF06 | Debe | Seguridad | RF01–RF04, RF23 | Verificar permisos también en el servicio que ejecuta la acción. El primer usuario es superadministrador y da de alta a las demás cuentas. | Con cada rol, probar una acción permitida y una restringida. Un vendedor intenta crear un administrador y la operación se rechaza. Tras cerrar sesión se debe volver a autenticar. | Altas indebidas y cambios de ventas o permisos sin autorización. |
| RNF07 | Debe | Validación | RF05, RF12, RF19, RF20 | Validar los datos antes de guardarlos. Revisar dígito del RUT, teléfono, correo, fechas, cantidades y precios. Distinguir capacidad inicial, saldo y costo de entrada. | Rechazar RUT inválido, correo mal formado, teléfono inválido, fechas invertidas y reserva de cero personas. Admitir saldo cero en una salida agotada. | Datos de contacto inutilizables y ofertas imposibles de vender. |
| RNF08 | Debe | Persistencia | RF16, RF19–RF21, RF23 | Registrar reserva y pago en una transacción local. Revalidar cupos y revertir ante fallos. Si se implementa H14, incluir el evento de sincronización en la misma transacción. | Con un cupo, intentar dos confirmaciones concurrentes. Solo una obtiene código y pago. Provocar un fallo entre escrituras y comprobar que se conserva el estado anterior. Repetir sin conexión a internet. Si se implementa H14, comprobar que el evento pendiente se guarda o revierte junto con la operación local. | Sobreventa, cobro duplicado o venta sin respaldo. |
| RNF09 | Debe | Mantenibilidad | RF11–RF24, RF25 | Separar interfaz, servicios de aplicación, dominio y acceso a datos. Mantener coherencia con las clases y relaciones del equipo. | Seguir “reservar” desde la pantalla al servicio y al repositorio. Ejecutar la regla de cupos sin abrir la ventana y comprobar que la vista no contiene SQL. | Duplicación de reglas y cambios que rompen otros módulos. |
| RNF10 | Debe | Usabilidad | RF01, RF16, RF19, RF20 | Mostrar mensajes comprensibles ante fallos y tiempos de espera. Capturar excepciones específicas, resolver el fallo o propagarlo y registrar solo información depurada. | Forzar datos inválidos, falta de cupos y fallos locales; si se implementa H14, probar también caída de red y espera agotada. Verificar avisos diferenciados, sin códigos internos, SQL, rutas ni datos personales. Comprobar que ninguna excepción se silencie con except/pass. | Exposición de datos o repetición de un pago por incertidumbre. |
| RNF11 | Debería | Rendimiento | RF16, RF17, RF19, RF22 | Listar, buscar y confirmar localmente en menos de dos segundos en el equipo de demostración. Si se implementa H14, sincronizar fuera de la interacción. | Para la medición propuesta, cargar 100 salidas y 1.000 reservas de prueba. Cronometrar diez ejecuciones de cada operación y registrar el máximo, el volumen y el equipo. | Esperas en el mesón y clics repetidos al confirmar. |
| RNF12 | Debe | Calidad | Transversal · guía ES4 | Mantener el proyecto en Git con instrucciones de ejecución y un registro del apoyo de IA y de la validación realizada por el equipo. | Pedir a otro integrante que ejecute el proyecto siguiendo el README. Contrastar un cambio asistido por IA con su revisión y evidencia de prueba. | Entrega irreproducible o decisiones que el equipo no puede defender. |

Autenticación. La sal es un valor aleatorio que bcrypt genera al crear o cambiar una contraseña. Queda incorporada en el hash almacenado. En el inicio de sesión, la biblioteca verifica la contraseña ingresada con ese valor.

En cada verificación se registrará el resultado observado, la versión del código y la evidencia. Las pruebas usarán datos de ejemplo.

## 2. Protección de datos y continuidad

Estos criterios detallan la aplicación de RNF03, RNF05, RNF06, RNF07, RNF08 y RNF10. Mantienen sus identificadores originales para que cada prueba pueda vincularse a la matriz.

| Tema | Condición | Verificación | Riesgo |
| --- | --- | --- | --- |
| Seguridad de datos | Cifrar RUT, nombre, apellido, teléfono y correo cuando deban recuperarse. Calcular índices HMAC con clave independiente sobre el RUT y el teléfono normalizados. El RUT del cliente es único. Varias personas pueden compartir teléfono. Proteger también observaciones y motivos. | Registrar dos clientes con teléfono compartido. Verificar el cifrado, la coincidencia del índice telefónico y que un RUT con y sin puntos identifica al mismo cliente. Solo un rol autorizado puede visualizar los datos recuperados. | Exposición de datos personales y duplicación de clientes. |
| Sesión y comunicación | Se propone cerrar la sesión tras 15 minutos de inactividad. Si se implementa H14, limitar esperas y reintentos, verificar certificado y host por TLS y configurar la ruta CA. | Dejar vencer la sesión y comprobar que exige acceso de nuevo. Si se implementa H14, cortar la red y probar TLS inválido: envíos pendientes sin degradar la verificación. | Uso de sesiones abandonadas o envío a un destino sin verificar. |
| Continuidad sin conexión | Debe: operar en SQLite sin red según el rol. Debería (H14): guardar el evento único junto con el cambio y aplicarlo una sola vez en Supabase al recuperar la red. | Sin red, actualizar un paquete, confirmar una venta y devolver un cupo en SQLite. Si se implementa H14, reconectar y repetir el envío: cada cambio aparece una sola vez en ambas bases. | Ventas perdidas o duplicadas después de un corte. |

### Mensajes previstos en la interfaz

| Situación | Mensaje al usuario |
| --- | --- |
| Credenciales inválidas o cuenta temporalmente bloqueada | No fue posible iniciar sesión. Revisa tus datos o vuelve a intentarlo más tarde. |
| El último cupo lo ocupó otra venta | Ya no quedan cupos suficientes para esta salida. Elige otra fecha o ajusta la cantidad. |
| Venta confirmada en SQLite (sin red) | Reserva confirmada en el equipo. Con sincronización activa: «Se enviará cuando vuelva la conexión». |
| Fallo antes de confirmar la transacción | No se pudo confirmar la reserva. Revisa el historial antes de volver a intentarlo. |

### Alcance de la operación sin conexión

En la demostración, los tres roles utilizan el mismo equipo autorizado. Con o sin internet, SQLite permite iniciar sesión, administrar cuentas y catálogo, vender, resolver cancelaciones, registrar devoluciones y consultar historial y reportes según los permisos, sin depender de Supabase. La sincronización con Supabase (H14) tiene prioridad Debería; no condiciona la entrega del núcleo local.

Diseño de H14, si se implementa: cada cambio se guarda con su evento pendiente en una transacción local. Al recuperar la red, Supabase aplica cada identificador único una sola vez. Ante una espera agotada se reintenta con el mismo ID y se marca enviado al recibir confirmación.

La evaluación utiliza una sola base local de escritura. Varios equipos desconectados requerirían asignar cupos por dispositivo o esperar confirmación central. Si se implementa H14, la cola persiste entre jornadas y se envía cuando hay red.

## 3. Reglas de negocio

Las reglas del levantamiento se precisan con los acuerdos de la agencia sobre pagos completos, cancelaciones y control de cupos.

| ID | Regla | Relacionado con | Criterio de comprobación |
| --- | --- | --- | --- |
| RN01 | Costo base del paquete = suma de los costos de entrada de sus destinos (por ejemplo, Mina de Lota + un museo). | RF13 | Con entradas de $5.000 y $7.000, verificar costo base de $12.000. |
| RN02 | El precio por persona cubre las entradas y los gastos previstos. Para un margen sobre el precio de venta, dividir el costo unitario por (1 − margen). Redondear al peso. El precio incluye las entradas de todos los destinos del paquete. Antes de confirmar, el vendedor le muestra al cliente el detalle con la entrada de cada destino y el precio final. | RF14 | Con costo unitario de $15.000 y margen del 25 %, verificar $20.000 por persona y el detalle de cada entrada antes de confirmar. |
| RN03 | Cupos libres de una salida = capacidad − cupos vendidos vigentes. Los cupos vendidos vigentes son los confirmados menos las cantidades de cancelaciones aprobadas. El saldo mínimo es cero. | RF16, RF20 | Con capacidad 10, cinco cupos confirmados y dos cancelados con aprobación, verificar siete cupos libres; con diez cupos vigentes, verificar saldo cero. |
| RN04 | Una reserva únicamente podrá confirmarse cuando existan cupos suficientes y el cliente haya realizado el pago completo. Si dos clientes solicitan el último cupo, tendrá prioridad quien confirme primero su compra. Las reservas no confirmadas no descontarán cupos. Si se recibió dinero, se devuelve íntegramente por el medio original. | RF20 | Intentar confirmar con pago incompleto o cupos insuficientes: no confirmar ni descontar cupos y devolver cualquier importe recibido por el medio original. Con dos solicitudes para el último cupo en la misma base, comprobar que solo una se confirma. |
| RN05 | Una cancelación aprobada libera solo los cupos devueltos. El sistema registra el reembolso al precio unitario original y por el mismo medio de pago. Una solicitud pendiente conserva los cupos activos. | RF23 | Cancelar un cupo de una reserva de tres a $20.000; verificar dos activos y un registro de devolución de $20.000 al medio original. Una solicitud pendiente no libera cupos. |
| RN06 | Una salida agotada, vencida o ya iniciada se mantiene en el historial y se excluye del catálogo de ventas. | RF16, RF18 | Consultar oferta e historial con salidas agotadas, vencidas o iniciadas; no deben estar en venta y sí deben conservarse en historial. |
| RN07 | Cada salida tiene un guía habilitado. No puede haber dos asignaciones simultáneas para el mismo guía. | RF10 | Intentar asignar el mismo guía a dos salidas solapadas; comprobar el rechazo y que se permite otra asignación en fechas habilitadas no superpuestas. |
| RN08 | El cliente compra por medio de un vendedor. La venta queda ligada a quien la registró y el cliente puede recibir atención de otro agente autorizado. | RF19, RF21 | Registrar la compra con un vendedor y una atención posterior con otro autorizado; comprobar que se conserva la identidad del vendedor original y la del responsable de la atención. |

## 4. Consistencia y seguimiento

- Los identificadores RNF01–RNF12 y RN01–RN08 coinciden con el informe y se mantienen sin guion.
- RNF03 (bloqueo por intentos) y RNF10 (mensajes y manejo de errores) conservan la prioridad Debe del informe. El backlog actualizado mantiene estas prioridades. RNF11 conserva Debería.
- RN02 mantiene el margen sobre el precio de venta, la inclusión de todas las entradas y el detalle del precio antes de confirmar.
- La RN04 incluye la devolución de cualquier importe recibido si la venta no se confirma. Los criterios de comprobación son pruebas previstas.
- H14 (sincronización con Supabase) tiene prioridad Debería. RNF08 mantiene Debe para la integridad transaccional local; los controles de sincronización se exigen si H14 se implementa.
- Se mantiene el alcance de una sola base local de escritura para la demostración; no se garantiza disponibilidad global de cupos entre varios equipos desconectados.

**Documentos relacionados:** [Requerimientos funcionales](01_requerimientos_funcionales.md) · [Backlog](../planificacion/backlog_y_sprints.md) · [Trazabilidad](../trazabilidad_y_revision.md).
