# Requerimientos no funcionales y reglas de negocio

**Proyecto:** Viajes Aventura · TI3021 · Programación Orientada a Objeto Seguro · ES4  
**Fuente:** [Informe Técnico Grupal](../../Informe/README.md), apartados 2.2 y 2.3.

**Responsable:** Matías Avello · [Issue #2](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/2) · Criterio ES4 4.1.1

## 1. Requerimientos no funcionales

Los 12 requisitos indican prioridad, trazabilidad, riesgo y criterio de aceptación. El bloqueo por intentos fallidos y los mensajes seguros son obligatorios para el equipo. Las comprobaciones se ejecutarán sobre la aplicación implementada. Se conservan 11 requisitos con prioridad Debe (Must) y uno Debería (Should: RNF11). Los criterios de verificación son pruebas previstas, no resultados de ejecución.

| ID | Prioridad | Categoría | Trazabilidad | Requisito | Cómo se verificará | Riesgo |
| --- | --- | --- | --- | --- | --- | --- |
| RNF01 | Debe | Seguridad | RF01, RF03 | Al crear o cambiar una contraseña, generar una sal aleatoria nueva con bcrypt y guardar el hash resultante en el registro del usuario. | Crear dos cuentas de prueba con igual contraseña. Comparar los hashes, comprobar que difieren y verificar que solo la contraseña correcta permite entrar. | Lectura y reutilización de las claves de empleados. |
| RNF02 | Debe | Seguridad | RF01, RF03 | Aplicar la política del informe al crear o cambiar la clave. Se exigen al menos ocho caracteres, con letras y números. | Intentar guardar una clave corta y otra sin números. Luego guardar una conforme y comprobar la autenticación. | Acceso mediante claves que incumplen la política acordada. |
| RNF03 | Debe | Seguridad | RF01 | Limitar los intentos de acceso y bloquear temporalmente la cuenta tras tres fallos consecutivos. | Como criterio de prueba, al tercer fallo se bloquea por cinco minutos. Una clave correcta durante el bloqueo tampoco permite entrar. Tras vencer el plazo debe funcionar. | Adivinación repetida de credenciales. |
| RNF04 | Debe | Seguridad | RF05–RF08, RF19, RF22 | Pasar los valores como parámetros en las consultas de lectura y escritura en SQLite y en las operaciones de H14 con Supabase. | Revisar las consultas. Guardar un cliente cuyo apellido incluya un apóstrofo y consultar la reserva por su código. El apellido debe recuperarse completo. | Alteración de consultas y pérdida de integridad. |
| RNF05 | Debe | Seguridad | RF01, RF19 | Cargar la configuración privada desde el entorno local. El repositorio incluye únicamente nombres de variables y valores de ejemplo. | Revisar archivos versionados y mensajes de arranque. Quitar una variable requerida y comprobar que el aviso indica cómo continuar sin mostrar su valor. | Exposición de credenciales o claves de protección. |
| RNF06 | Debe | Seguridad | RF01–RF04, RF23 | Verificar permisos también en el servicio que ejecuta la acción. El primer usuario es superadministrador y da de alta a las demás cuentas. | Con cada rol, probar una acción permitida y una restringida. Un vendedor intenta crear un administrador y la operación se rechaza. Tras cerrar sesión se debe volver a autenticar. | Altas indebidas y cambios de ventas o permisos sin autorización. |
| RNF07 | Debe | Validación | RF05, RF12, RF19, RF20 | Validar los datos antes de guardarlos. Revisar dígito del RUT, teléfono, correo, fechas, cantidades y precios. Distinguir capacidad inicial, saldo y costo de entrada. | Rechazar RUT inválido, correo mal formado, teléfono inválido, fechas invertidas y reserva de cero personas. Admitir saldo cero en una salida agotada. | Datos de contacto inutilizables y ofertas imposibles de vender. |
| RNF08 | Debe | Persistencia | RF16, RF19–RF21, RF23 | En modo local confirmar reserva, pago y evento en una transacción. Revalidar cupos. En modo vinculado guardar la solicitud cifrada hasta la decisión de Supabase. | Probar dos ventas del último cupo y un fallo en pago. En modo vinculado reintentar el mismo código y verificar una sola venta, sin asignación anticipada. | Sobreventa, duplicados o pérdida de integridad. |
| RNF09 | Debe | Mantenibilidad | RF11–RF24, RF25 | Separar interfaz, servicios de aplicación, dominio y acceso a datos. Mantener coherencia con las clases y relaciones del equipo. | Seguir “reservar” desde la pantalla al servicio y al repositorio. Ejecutar la regla de cupos sin abrir la ventana y comprobar que la vista no contiene SQL. | Duplicación de reglas y cambios que rompen otros módulos. |
| RNF10 | Debe | Usabilidad | RF01, RF16, RF19, RF20 | Mostrar mensajes comprensibles ante fallos y tiempos de espera. Capturar excepciones específicas, resolver el fallo o propagarlo y registrar solo información depurada. | Forzar datos inválidos, falta de cupos y fallos locales. En modo vinculado, probar también caída de red y espera agotada. Verificar avisos diferenciados, sin códigos internos, SQL, rutas ni datos personales. Comprobar que ninguna excepción se silencie con except/pass. | Exposición de datos o repetición de un pago por incertidumbre. |
| RNF11 | Debería | Rendimiento | RF16, RF17, RF19, RF22 | Listar, buscar y confirmar localmente en menos de dos segundos en el equipo de demostración. En modo vinculado, sincronizar fuera de la interacción. | Para la medición propuesta, cargar 100 salidas y 1.000 reservas de prueba. Cronometrar diez ejecuciones de cada operación y registrar el máximo, el volumen y el equipo. | Esperas en el mesón y clics repetidos al confirmar. |
| RNF12 | Debe | Calidad | Transversal · guía ES4 | Mantener el proyecto en Git con instrucciones de ejecución y un registro del apoyo de IA y de la validación realizada por el equipo. | Pedir a otro integrante que ejecute el proyecto siguiendo el README. Contrastar un cambio asistido por IA con su revisión y evidencia de prueba. | Entrega irreproducible o decisiones que el equipo no puede defender. |

Autenticación. La sal es un valor aleatorio que bcrypt genera al crear o cambiar una contraseña. Queda incorporada en el hash almacenado. En el inicio de sesión, la biblioteca verifica la contraseña ingresada con ese valor.

En cada verificación se registrará el resultado observado, la versión del código y la evidencia. Las pruebas usarán datos de ejemplo.

## 2. Protección de datos y continuidad

Estos criterios detallan la aplicación de RNF03, RNF05, RNF06, RNF07, RNF08 y RNF10. Mantienen sus identificadores originales para que cada prueba pueda vincularse a la matriz.

| Tema | Condición | Verificación | Riesgo |
| --- | --- | --- | --- |
| Seguridad de datos | Cifrar RUT, nombre, apellido, teléfono y correo cuando deban recuperarse. Calcular índices HMAC con clave independiente sobre el RUT y el teléfono normalizados. El RUT del cliente es único. Varias personas pueden compartir teléfono. Proteger también observaciones y motivos. | Registrar dos clientes con teléfono compartido. Verificar el cifrado, la coincidencia del índice telefónico y que un RUT con y sin puntos identifica al mismo cliente. Solo un rol autorizado puede visualizar los datos recuperados. | Exposición de datos personales y duplicación de clientes. |
| Sesión y comunicación | Al solicitar una operación protegida, el servicio comprueba si han transcurrido 15 minutos de inactividad y exige volver a iniciar sesión si se cumplió el plazo. En modo vinculado, limitar esperas y reintentos, verificar certificado y host por TLS y configurar la ruta CA. | Dejar vencer la sesión y comprobar que exige acceso de nuevo. En modo vinculado, cortar la red y probar TLS inválido: envíos pendientes sin degradar la verificación. | Uso de sesiones abandonadas o envío a un destino sin verificar. |
| Continuidad sin conexión | En modo local, SQLite puede confirmar sin red. Con H14 activo, una solicitud pendiente no descuenta cupos ni acredita pagos locales. Si se pierde la respuesta, consultar con el mismo código. | Interrumpir la red, comprobar el estado y recuperar la conexión. Validar el código y el número final de pagos. | Duplicación de ventas. |

### Mensajes previstos en la interfaz

| Situación | Mensaje al usuario |
| --- | --- |
| Credenciales inválidas o cuenta temporalmente bloqueada | No se pudo iniciar sesión. Revisa tus datos o vuelve a intentar más tarde. |
| El último cupo lo ocupó otra venta | No hay cupos suficientes para completar la reserva. |
| Venta confirmada en modo local | Reserva confirmada correctamente. |
| Solicitud vinculada sin respuesta definitiva | Pendiente de confirmación. Esta referencia no garantiza cupos. Consulta su estado antes de repetir la operación. |
| Fallo antes de confirmar la transacción | No se pudo confirmar la reserva. Revisa el historial antes de volver a intentarlo. |

### Alcance de la operación sin conexión

El núcleo local utiliza SQLite. El README indica las operaciones disponibles de cada rol. H14 es opcional y solo admite una instalación por proyecto.

En H14 el catálogo se envía desde SQLite. La solicitud de venta pendiente se reintenta con el mismo identificador. Si cambia el precio o faltan cupos, la operación requiere revisión. La sincronización de devoluciones queda fuera del alcance actual.

La evaluación utiliza una sola base local de escritura. Varios equipos desconectados requerirían asignar cupos por dispositivo o esperar confirmación central. En modo vinculado, la cola persiste entre jornadas. La aplicación reintenta el envío cuando está abierta y recupera la conexión.

## 3. Reglas de negocio

Las reglas del levantamiento se precisan con los acuerdos de la agencia sobre pagos completos, cancelaciones y control de cupos.

| ID | Regla | Relacionado con | Criterio de comprobación |
| --- | --- | --- | --- |
| RN01 | Costo base del paquete = suma de los costos de entrada de sus destinos (por ejemplo, Mina de Lota + un museo). | RF13 | Con entradas de $5.000 y $7.000, verificar costo base de $12.000. |
| RN02 | El precio por persona cubre las entradas y los gastos previstos. Para un margen sobre el precio de venta, dividir el costo unitario por (1 − margen). Redondear al peso. El precio incluye la suma de las entradas al publicar la salida. Las tarifas actuales se muestran como referencia y no modifican esa suma. Antes de confirmar, el vendedor le muestra al cliente el detalle con la entrada de cada destino y el precio final. | RF14 | Con costo unitario de $15.000 y margen del 25 %, verificar $20.000 por persona y el detalle de cada entrada antes de confirmar. |
| RN03 | Cupos libres de una salida = capacidad − cupos vendidos vigentes. Los cupos vendidos vigentes son los confirmados menos las cantidades de cancelaciones aprobadas. El saldo mínimo es cero. | RF16, RF20 | Con capacidad 10, cinco cupos confirmados y dos cancelados con aprobación, verificar siete cupos libres; con diez cupos vigentes, verificar saldo cero. |
| RN04 | Una reserva únicamente podrá confirmarse cuando existan cupos suficientes y el cliente haya realizado el pago completo. Si dos clientes solicitan el último cupo, tendrá prioridad quien confirme primero su compra. Las reservas no confirmadas no descontarán cupos. Si se recibió dinero, se devuelve íntegramente por el medio original. | RF20 | Intentar confirmar con pago incompleto o cupos insuficientes: no confirmar ni descontar cupos y devolver cualquier importe recibido por el medio original. Con dos solicitudes para el último cupo en la misma base, comprobar que solo una se confirma. |
| RN05 | Una cancelación aprobada libera solo los cupos devueltos. El sistema registra el reembolso al precio unitario original y por el mismo medio de pago. Una solicitud pendiente conserva los cupos activos. | RF23 | Cancelar un cupo de una reserva de tres a $20.000; verificar dos activos y un registro de devolución de $20.000 al medio original. Una solicitud pendiente no libera cupos. |
| RN06 | Solo se ofrecen salidas publicadas, futuras, con cupos libres, paquete activo y todos sus destinos disponibles. Retirar un destino conserva el historial y bloquea las nuevas ventas del recorrido. | RF07, RF16, RF18 | Consultar oferta e historial con salidas agotadas, vencidas, iniciadas o con un destino retirado. Verificar que quedan fuera de la oferta y se conservan en el historial. |
| RN07 | Cada salida tiene un guía habilitado. No puede haber dos asignaciones simultáneas para el mismo guía. | RF10 | Intentar asignar el mismo guía a dos salidas solapadas; comprobar el rechazo y que se permite otra asignación en fechas habilitadas no superpuestas. |
| RN08 | El cliente compra por medio de un vendedor. La venta queda ligada a quien la registró y el cliente puede recibir atención de otro agente autorizado. | RF19, RF21 | Registrar la compra con un vendedor y una atención posterior con otro autorizado; comprobar que se conserva la identidad del vendedor original y la del responsable de la atención. |

**Reglas agregadas por el equipo el 17/12/2026** (cambio de alcance, sin aprobación docente):

| ID | Regla | Relacionado con | Criterio de comprobación | Estado |
| --- | --- | --- | --- | --- |
| RN09 | Reutilizar una salida o un recorrido no altera las reservas ni los recorridos anteriores. | RF18 | Reutilizar una salida con ventas y verificar que las ventas anteriores no cambian. | Implementada para salidas; copiar un paquete con recorrido distinto queda como trabajo futuro |
| RN10 | El transporte se incluye en el precio de la salida. | RF19 | — | Trabajo futuro: la movilización sigue opcional en las reservas |
| RN11 | Una venta conserva el precio contratado; las devoluciones usan ese precio. | RF28, RF23 | Cambiar tarifas después de vender y devolver un cupo al precio original. | Implementada |
| RN12 | El RUT del cliente es único y no se edita libremente. | RF26 | Registrar dos veces el mismo RUT y actualizar el contacto sin cambiar el RUT. | Implementada |
| RN13 | Solo hay comprobante de reservas confirmadas, cancelaciones aprobadas y devoluciones registradas; nunca de solicitudes pendientes. | RF29 | Pedir el comprobante de un código inexistente o pendiente y verificar el rechazo. | Implementada |

## 4. Consistencia y seguimiento

- Los identificadores RNF01–RNF12 y RN01–RN08 coinciden con el informe y se mantienen sin guion.
- RNF03 (bloqueo por intentos) y RNF10 (mensajes y manejo de errores) conservan la prioridad Debe del informe. El backlog actualizado mantiene estas prioridades. RNF11 conserva Debería.
- RN02 mantiene el margen sobre el precio de venta, la inclusión de todas las entradas y el detalle del precio antes de confirmar.
- La RN04 incluye la devolución de cualquier importe recibido si la venta no se confirma. Los criterios de comprobación son pruebas previstas.
- H14 conserva la prioridad «Debería» y está implementada en modo vinculado. RNF08 mantiene la prioridad «Debe». La integridad transaccional local se exige en ambos modos y los controles de sincronización se aplican cuando la instalación está vinculada a Supabase.
- Se mantiene el alcance de una sola base local de escritura para la demostración; no se garantiza disponibilidad global de cupos entre varios equipos desconectados.

**Documentos relacionados:** [Requerimientos funcionales](01_requerimientos_funcionales.md) · [Backlog](../planificacion/backlog_y_sprints.md) · [Trazabilidad](../trazabilidad_y_revision.md).
