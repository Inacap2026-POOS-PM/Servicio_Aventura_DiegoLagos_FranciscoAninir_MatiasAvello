# Informe técnico grupal · Viajes Aventura

**Servicio Aventura** es la aplicación de escritorio que desarrollamos para gestionar destinos, programar salidas turísticas y registrar reservas con pago completo.

[Consultar el informe en PDF](./Informe_Tecnico_Grupal_Viajes_Aventura.pdf) · [Volver al proyecto](../README.md)

**INACAP · TI3021 · Programación Orientada a Objeto Seguro · Evaluación Sumativa 4**

| Antecedente | Detalle |
| --- | --- |
| Docente | Nilson Guerra |
| Entrega | 18 de diciembre de 2026 |
| Versión analizada | [`d22cd1e`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/tree/d22cd1e7945007f871c4a76e2057c8df7c30c931) |

| Integrante | GitHub | Responsabilidad principal |
| --- | --- | --- |
| Diego Lagos | [diegolagoslagos5-ctrl](https://github.com/diegolagoslagos5-ctrl) | Liderazgo del proyecto y calidad |
| Matías Avello | [K1ngScode](https://github.com/K1ngScode) | Seguridad y gestión de datos |
| Francisco Aniñir | [franciscosan75223-sys](https://github.com/franciscosan75223-sys) | Gestión de datos y calidad |

## Índice

| Sección | Páginas del PDF |
| --- | ---: |
| [Introducción](#introducción) | 3 |
| [4.1.1 Análisis de requerimientos](#411-análisis-de-requerimientos) | 4–12 |
| [4.1.2 Modelado de la solución](#412-modelado-de-la-solución) | 13–23 |
| [4.1.3 Planificación ágil](#413-planificación-ágil) | 24–28 |
| [4.1.4 Implementación y persistencia](#414-implementación-y-persistencia) | 29–35 |
| [4.1.5 Acceso seguro a la solución](#415-acceso-seguro-a-la-solución) | 36–40 |
| [Conclusión](#conclusión) | 41 |

Los diagramas UML y BPMN, la carta Gantt y las capturas de la aplicación se consultan en el [PDF del informe](./Informe_Tecnico_Grupal_Viajes_Aventura.pdf). Las referencias de cada figura indican la página correspondiente.

## Introducción

Viajes Aventura nació como una agencia dedicada a planificar y vender servicios turísticos. En sus inicios, el personal registraba los destinos, los paquetes y las reservas en un cuaderno. Para responder a una consulta, el vendedor debía revisar qué lugares seguían disponibles, sumar el costo de las entradas y comprobar cuántos cupos quedaban para la fecha solicitada.

La dificultad aparecía cuando varios vendedores necesitaban trabajar con la misma información. Una reserva que aún no figuraba en el cuaderno podía llevar a ofrecer un cupo ya vendido. También resultaba difícil saber quién había atendido al cliente, recuperar el precio acordado o limitar el acceso a sus datos personales. De estas necesidades surgió Servicio Aventura, una aplicación de escritorio que desarrollamos en Python para reunir la gestión de la agencia en un solo sistema.

El proyecto comenzó con el análisis del caso y una entrevista en la que el docente representó a la agencia. A partir de esa conversación, definimos quién realizaría cada tarea y organizamos los requerimientos en cuatro áreas de trabajo. Las tres primeras corresponden a la gestión de destinos, paquetes turísticos y reservas. La cuarta reúne la administración de cuentas, los permisos y la protección de la información.

Para diseñar la solución, representamos en diagramas BPMN los pasos que sigue el personal para preparar una salida, confirmar una venta y atender una cancelación. Con los casos de uso UML delimitamos las funciones del vendedor, del administrador y del superadministrador. Al diseñar las clases, distinguimos el paquete de cada salida para que la agencia pudiera repetir un recorrido en distintas fechas sin alterar las reservas anteriores.

Organizamos el desarrollo en dos sprints y una etapa de cierre. Para que la interfaz gráfica y la consola aplicaran las mismas reglas, separamos la presentación, los servicios de aplicación, el dominio y la infraestructura. En este informe explicamos cómo esas decisiones se reflejan en el código y contrastamos los resultados de las pruebas con las necesidades que dieron origen al proyecto.

## 4.1.1 Análisis de requerimientos

### Del cuaderno de reservas a una venta verificable

*I.4 · Página 4 del PDF*

Cuando dos personas piden el último cupo, la agencia necesita saber a quién puede confirmar el viaje. Una anotación en el cuaderno deja abiertas tres preguntas. ¿Quedaba espacio cuando se recibió el pago? ¿Quién hizo la venta? ¿Cuánto corresponde devolver si un pasajero desiste?

En Servicio Aventura separamos el recorrido de la salida. El paquete reúne los destinos en orden. La salida fija fechas, guía, punto de encuentro, precio y capacidad. Así podemos volver a ofrecer el recorrido el mes siguiente sin modificar lo que compraron los pasajeros anteriores.

#### Objetivo y resultados esperados

Desarrollar una aplicación de escritorio en Python para que el personal de Viajes Aventura pueda mantener el catálogo, vender con un saldo comprobable y recuperar el historial sin exponer las credenciales ni los datos de contacto.

| Problema de la guía | Objetivo operativo | Cómo se reconoce el resultado |
| --- | --- | --- |
| Destinos sin control | Actualizar el catálogo y retirar destinos. | Un retiro impide nuevas ventas del recorrido y conserva las anteriores. |
| Paquetes manuales | Programar una salida y cotizar con criterios comunes. | La agenda admite al guía y el precio incluye los costos previstos. |
| Seguimiento difícil | Relacionar cliente, vendedor, salida y pago. | Una búsqueda devuelve el código, la fecha y los cupos activos. |
| Datos sensibles | Limitar permisos y proteger los datos guardados. | Una cuenta de ventas no puede crear usuarios. El RUT se busca por índice. |
| Trabajo repetido | Reutilizar recorridos y consultar resultados. | El precio contratado se mantiene y el reporte distingue pagos de devoluciones. |

#### Quién opera la aplicación

El cliente entrega sus datos al vendedor. El registro de usuarios que pide la guía se concreta mediante el alta controlada del personal. El administrador mantiene la oferta y el superadministrador también gestiona cuentas. Los pagos y devoluciones son registros internos en pesos chilenos, sin transferencias bancarias.

> **Alcance.** SQLite sostiene la operación local. Supabase es opcional y cambia el momento en que se puede prometer un cupo.

### Acceso del personal y administración de destinos

*G.1, G.2 y G.3 · Página 5 del PDF*

RF identifica una función y H una historia de usuario. Los primeros 25 requisitos derivan de la guía, la entrevista y las revisiones del docente. Para priorizar usamos MoSCoW. Marcamos **M (Debe)** cuando omitir la función impide vender, proteger registros o cumplir la guía. **S (Debería)** identifica una mejora con una alternativa operativa. La letra expresa necesidad, aun si la función ya está programada.

| ID y nivel | Función que se exige | Criterio de aceptación | Historia |
| --- | --- | --- | --- |
| RF01 · M | El personal debe iniciar sesión con usuario y contraseña. | Solo una cuenta habilitada con clave válida abre el menú. | H03 |
| RF02 · M | El usuario debe poder cerrar su sesión. | Tras salir, otra operación protegida requiere autenticarse. | H03 |
| RF03 · M | Crear una sola cuenta inicial de superadministrador. Esta da de alta, modifica y desactiva al personal. | Un segundo arranque no repite el alta. El titular asigna el rol de administrador o vendedor. | H02 |
| RF04 · M | Limitar las funciones a los permisos de la cuenta activa. | El menú y el servicio rechazan operaciones ajenas al rol. | H02, H13 |
| RF05 · M | Administración registra nombre, descripción, ubicación, entrada y disponibilidad del destino. | Se recupera el destino con su costo entero en CLP, incluso con entrada gratuita. | H04 |
| RF06 · M | Permitir al administrador corregir los datos del destino. | La consulta refleja el cambio. Las ventas previas mantienen su valor. | H04 |
| RF07 · M | Retirar el destino o eliminarlo físicamente cuando proceda. | El retiro excluye la oferta. El borrado exige modo local sin vínculo ni referencias. | H04 |
| RF08 · M | Listar los destinos disponibles para preparar recorridos. | El listado de disponibles excluye los retirados. | H04 |

#### Por qué este orden

Antes de crear un paquete hay que conocer el costo de cada entrada y quién tiene permiso para editarlo. El retiro conserva referencias históricas y evita que una corrección administrativa destruya el respaldo de una venta.

[Especificación funcional y criterios de origen](../docs/requerimientos/01_requerimientos_funcionales.md)

### Guías, paquetes turísticos y salidas

*G.1–G.3 · Página 6 del PDF*

Una misma ruta puede venderse en varias fechas. El requisito de disponibilidad corresponde a cada salida. Esto permite que un viaje agotado siga en el historial mientras se ofrece la próxima fecha del mismo paquete.

| ID y nivel | Función que se exige | Criterio de aceptación | Historia |
| --- | --- | --- | --- |
| RF09 · S | Registrar y listar guías con nombre, teléfono, correo y días habilitados. | El alta valida el contacto y evita días duplicados. Se recupera la ficha. | H05 |
| RF10 · M | Asignar un guía habilitado para todas las fechas del viaje. | Se rechazan días incompatibles y asignaciones superpuestas. | H05 |
| RF11 · M | Crear un paquete con uno o más destinos en el orden de visita. | El recorrido vacío se rechaza. La consulta conserva el orden. | H06 |
| RF12 · M | Programar inicio, término, punto de encuentro, guía y capacidad. | El inicio es futuro, el intervalo es válido y el cupo máximo es positivo. | H06 |
| RF13 · M | Sumar las entradas de los destinos del recorrido. | Dos entradas de $5.000 y $7.000 dan un costo base de $12.000. | H07 |
| RF14 · M | Calcular el precio individual con entradas, gastos variables, costos fijos y margen sobre la venta. | El precio se expresa en pesos enteros. El margen debe estar entre 0 % y menos de 100 %. | H07 |
| RF15 · M | Editar o retirar paquetes. Restringir el borrado definitivo. | Solo se borra en modo local sin vínculo, salidas ni reservas asociadas. | H06 |
| RF16 · M | Mostrar al vendedor recorridos vendibles, fechas, cupos libres y precio por persona. | Exige publicación, fecha futura, paquete activo, saldo positivo y destinos disponibles. | H08 |

#### Una dependencia que afecta la prioridad

El alta de un guía nuevo es una mejora si ya hay guías registrados. Verificar la agenda es obligatorio en cada programación. Por eso RF09 y RF10 comparten una historia, pero tienen distinta prioridad.

> **Criterio de retiro.** Si un destino cierra, el recorrido deja de ofrecerse. Una reserva confirmada conserva su precio y queda disponible para consulta.

### Venta, seguimiento y atención después de la compra

*G.1–G.3 · Página 7 del PDF*

| ID y nivel | Función que se exige | Criterio de aceptación | Historia |
| --- | --- | --- | --- |
| RF17 · S | Filtrar salidas por fecha y cupos. La ventana añade destino y precio máximo. | Ventas y administración pueden acotar la oferta sin habilitar salidas inválidas. | H16 |
| RF18 · M | Usar una salida anterior como base para una nueva programación. | Revisar guía, capacidad y precio. Conservar el recorrido anterior y sus ventas. | H16 |
| RF19 · M | El vendedor registra salida, nombre, apellido, RUT, teléfono, correo, cupos y medio de pago. | Se identifica al cliente, se validan sus datos y se admiten observaciones y movilización opcionales. | H09 |
| RF20 · M | Confirmar la compra con pago íntegro y saldo suficiente. | Reserva y pago se guardan juntos. En modo vinculado solo confirma la decisión remota. | H09, H14 |
| RF21 · M | Conservar al vendedor original y registrar quién interviene en la atención posterior. | La atención posterior conserva al vendedor que registró la compra. | H09, H14 |
| RF22 · M | Buscar reservas por RUT o por código de reserva. | La consulta recupera la operación correcta con un RUT válido con o sin puntos. | H10 |
| RF23 · M | En modo local, corregir observaciones, cancelar cupos o solicitar revisión administrativa. | Una parcial oportuna devuelve solo lo pedido. El total y la parcial tardía requieren aprobación. | H11 |
| RF24 · M | Consultar historial por vendedor o paquete, fecha, salida y cupos. Emitir reportes por período. | Se distinguen comprados, devueltos y activos. Administración ve ocupación, pagos, devoluciones y resultado. | H10, H12, H18 |
| RF25 · M | Dar acceso a una interfaz gráfica de escritorio en Python según el rol. | Tras iniciar sesión, cada perfil ve las opciones que puede utilizar en ese modo. | H13 |

> **Límite de la atención.** Una solicitud en espera no genera comprobante ni descuenta cupos. En una venta confirmada, la petición de cancelar tampoco modifica el saldo hasta que se aprueba.

### Requerimientos complementarios de la aplicación

*G.1–G.3 · Página 8 del PDF*

El equipo añadió seis requisitos después de integrar el flujo principal. Los identificamos como mejoras del equipo, sin atribuirles aprobación docente. La separación permite evaluar el alcance original aunque una ampliación quede incompleta.

| ID y nivel | Función que se exige | Criterio de aceptación | Historia |
| --- | --- | --- | --- |
| RF26 · S | Registrar clientes, buscar su ficha e historial y actualizar teléfono o correo. | RUT único y estable. No se eliminan clientes con historial. | H17 |
| RF27 · S | Distinguir salidas disponibles, agotadas, en curso, finalizadas o retiradas de venta. | La vista deriva el estado de fecha, publicación, recorrido y saldo. La ampliación completa sigue parcial. | H16 |
| RF28 · S | Mantener el precio contratado cuando cambien entradas, costos o márgenes. | Las devoluciones se calculan con el valor original. El detalle por destino puede mostrar la tarifa actual. | H07, H11 |
| RF29 · S | Ver y guardar en TXT un comprobante interno de la venta confirmada. | Incluye cancelaciones aprobadas y reembolsos. Excluye RUT, teléfono, correo y costos internos. | H19 |
| RF30 · S | Permitir que el personal consulte su perfil y cambie la contraseña. | Exigir la clave actual, una nueva válida y su confirmación. Conservar el rol. | H20 |
| RF31 · S | Mostrar al vendedor sus solicitudes en la instalación vinculada. | La consulta separa los estados pendiente, confirmada y requiere revisión. | H14 |

#### Relación con las necesidades de la agencia

RF26 y RF29 permiten atender consultas con una ficha única y un comprobante que protege el contacto. RF27 y RF28 evitan confundir la disponibilidad actual con las condiciones de una compra ya registrada. RF30 y RF31 limitan el cambio de clave y la consulta de solicitudes a quien corresponde.

[Acuerdo de alcance del equipo](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/33) · [Criterios de paquetes y salidas](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/34)

### Seguridad del acceso y de las consultas

*G.1–G.3 · Página 9 del PDF*

Cada requisito no funcional (RNF) indica una condición de calidad y cómo comprobarla. Los controles de seguridad de esta sección se exigen desde el primer arranque.

| ID y nivel | Condición exigida | Evidencia o criterio de aceptación |
| --- | --- | --- |
| RNF01 · M | RF01 y RF03. Aplicar bcrypt con una sal nueva al crear o reemplazar una clave. | Dos cuentas con la misma contraseña deben tener hashes distintos. Cada hash valida su propia entrada. |
| RNF02 · M | RF01, RF03 y RF30. Exigir al menos ocho caracteres, una letra y un número. Respetar el máximo de 72 bytes UTF-8. | Una clave corta, sin número o demasiado extensa se rechaza antes de guardarla. Una confirmación distinta no cambia la contraseña. |
| RNF03 · M | RF01. Bloquear temporalmente después de tres fallos consecutivos. | Durante 300 segundos se rechaza incluso la contraseña correcta. Al terminar el plazo se permite un nuevo intento. |
| RNF04 · M | RF05–RF08, RF19 y RF22. Separar instrucciones de los valores aportados por el usuario. | Usar parámetros SQLite y argumentos de funciones remotas. Un apóstrofe válido se guarda como parte del dato. |
| RNF05 · M | RF01 y RF19. Cargar claves y configuración privada desde el entorno autorizado. | El repositorio conserva solo instrucciones y ejemplos. Una instalación existente requiere sus claves originales. |
| RNF06 · M | RF01–RF04 y RF23. Verificar la sesión y los permisos dentro del servicio. | Una cuenta de vendedor no crea administradores ni resuelve cancelaciones reservadas a administración. |

#### Decisión de diseño

El menú facilita el trabajo, pero la autorización se comprueba de nuevo donde se realiza la operación. Esto protege tanto el recorrido de la ventana como el de la consola y permite probar cada permiso sin abrir una pantalla.

[Requerimientos de calidad y negocio](../docs/requerimientos/02_requerimientos_no_funcionales.md) · [Pruebas de acceso](../tests/test_acceso.py)

### Integridad, continuidad y calidad de uso

*G.1–G.3 · Página 10 del PDF*

| ID y nivel | Condición exigida | Comprobación y vínculo funcional |
| --- | --- | --- |
| RNF07 · M | Validar identidad, contacto, fechas, cantidades y precios antes de escribir. | RF05, RF12, RF19 y RF20. Rechazar un dígito verificador erróneo, una fecha pasada o una cantidad superior al saldo. |
| RNF08 · M | Revalidar los cupos. Guardar venta, pago y evento en una transacción local o esperar la decisión remota con la solicitud cifrada. | RF16, RF19–RF21 y RF23. Un fallo de pago revierte todo. Dos intentos por el último cupo dejan una sola venta local. |
| RNF09 · M | Separar presentación, aplicación, dominio y persistencia. | RF11–RF25. El cálculo de precios se prueba sin interfaz. La consulta de datos reside en un repositorio. |
| RNF10 · M | Tratar excepciones específicas y explicar el fallo sin exponer rutas, consultas, credenciales o trazas. | RF01, RF16, RF19 y RF20. Los mensajes ante bloqueos, desconexiones y esperas deben orientar al empleado de forma segura. |
| RNF11 · S | Listar, buscar y confirmar localmente en menos de dos segundos por operación. Sincronizar fuera de la interacción. | RF16, RF17, RF19 y RF22. Falta medir cada operación en el equipo de demostración. El tiempo de instalación mide otro proceso. |
| RNF12 · M | Conservar en Git instrucciones de ejecución, cambios, decisiones de IA y evidencia de validación. | H15. Una segunda instalación debe poder reproducir el arranque. La bitácora identifica el aporte y la revisión por persona. |

#### Criterio de verificación de RNF11

En el equipo de demostración, fijar la versión, el volumen de datos y el modo local. Medir con un reloj monotónico desde la acción hasta el resultado visible. Repetir cada operación con datos equivalentes, separar la primera ejecución y registrar mediana, máximo y casos de dos segundos o más.

> **Decisión pendiente.** La prueba de instalación y el tiempo de la suite aportan información útil. Ninguna de esas mediciones permite acreditar RNF11.

### Cómo se decide si una plaza se puede vender

*G.3 e I.4 · Página 11 del PDF*

Las reglas de negocio (RN) se aplican tanto al mostrar una salida como al intentar confirmarla. El dato decisivo es el saldo comprobado en el momento de escribir la operación.

| Regla | Decisión de la agencia | Aplicación |
| --- | --- | --- |
| RN01 | El costo base es la suma de las entradas de los destinos del paquete. | RF13 |
| RN02 | Sumar gastos por persona y la parte de costos fijos. Aplicar el margen sobre la venta y redondear al peso al final. Mostrar entradas y precio. | RF14 |
| RN03 | Restar de la capacidad los cupos confirmados que siguen activos. Una devolución aprobada reduce los activos. | RF16, RF20 |
| RN04 | Exigir pago completo y cupos suficientes. La primera confirmación válida obtiene el último cupo. Una solicitud pendiente no lo reserva. | RF20 |
| RN05 | Una cancelación aprobada libera solo la cantidad autorizada y registra el reembolso por el medio y precio originales. | RF23 |
| RN06 | Exigir publicación, paquete activo, todos los destinos habilitados, inicio futuro y saldo positivo. | RF07, RF16, RF18 |
| RN07 | Asignar un guía habilitado para el intervalo completo sin viajes que se superpongan. | RF10 |
| RN08 | El vendedor registra la compra y queda identificado. Otro vendedor autorizado puede atender al cliente después. | RF19, RF21 |
| RN09 | Al reutilizar una salida, preservar el recorrido anterior y sus reservas. | RF18 |
| RN10 | Incluir transporte en el precio de la salida es una regla propuesta. Queda pendiente su implementación por salida. | RF19 |
| RN11 | Conservar el valor contratado para la venta y la devolución. | RF23, RF28 |
| RN12 | Mantener un único RUT por cliente sin edición libre. | RF26 |
| RN13 | Emitir comprobante de una venta confirmada e incluir únicamente cancelaciones aprobadas y devoluciones registradas. | RF29 |

RN01–RN08 corresponden al alcance base. RN09–RN13 se añadieron el 17 de diciembre. La devolución se registra internamente y la agencia debe gestionar cualquier movimiento efectivo de dinero.

### Precio, ocupación y resultado de una salida

*I.4 · Página 12 del PDF*

Un margen del 25 % indica que una cuarta parte del precio final queda disponible después de cubrir el costo previsto. Sumar 25 % al costo produciría otro resultado. La diferencia influye directamente en la rentabilidad del viaje.

#### Del costo al precio por pasajero

| Componente | Cálculo de ejemplo | Valor en CLP |
| --- | --- | --- |
| Entradas | Destino natural más destino cultural | $5.000 + $7.000 |
| Costo unitario | $12.000 + $2.000 + ($10.000 ÷ 10) | $15.000 |
| Precio publicado | $15.000 ÷ (1 − 0,25) | $20.000 |
| Margen unitario | ($20.000 − $15.000) ÷ $20.000 | 25 % |

El ejemplo del repositorio prevé diez pasajeros. Los $10.000 fijos aportan $1.000 por plaza y el gasto variable es $2.000. Salida.calcular_precio() usa fracciones, exige una previsión positiva dentro de la capacidad y redondea una sola vez, con medio peso hacia arriba.

#### Qué cambia cuando se devuelve un cupo

La primera fila resume la venta del reporte de la figura 13. La segunda muestra qué ocurriría si el cliente devolviera una plaza a tiempo. Se aplica el precio original de RN11.

| Estado | Activos | Libres | Ocupación | Ingreso neto | Resultado |
| --- | --- | --- | --- | --- | --- |
| Compra de tres | 3 | 7 | 30 % | $60.000 | $8.000 |
| Devuelve uno | 2 | 8 | 20 % | $40.000 | $2.000 |

Con dos pasajeros, el ingreso neto baja a $40.000. Se descuentan $10.000 fijos y dos veces $14.000 por entradas y gastos variables. Quedan $2.000. El margen efectivo es 5 % porque el gasto fijo se reparte entre menos pasajeros de los previstos.

> **Lectura del reporte.** Administración agrupa el rendimiento por inicio de la salida. «Mis ventas» y «Actividad de vendedores» usan la fecha de compra. Una compra de diciembre para enero puede aparecer en períodos distintos.

[Cálculo de la salida](../dominio/salida.py) · [Servicio de reportes](../aplicacion/servicio_reportes.py) · [Datos del ejemplo](../scripts/datos_ejemplo.py)

## 4.1.2 Modelado de la solución

### Atención del cliente por el vendedor

*G.6 · Página 13 del PDF*

> **[Figura 1 · PDF, página 13](./Informe_Tecnico_Grupal_Viajes_Aventura.pdf#page=13)**  
> El vendedor atiende al cliente, que no necesita una cuenta. «include» apunta a una acción obligatoria y «extend» al caso base que permite una acción opcional.

La venta exige datos válidos, pago íntegro y cupos suficientes. El vendedor puede filtrar salidas y consultar sus ventas. Solo entrega el comprobante de una reserva confirmada. Si una cancelación requiere revisión, los cupos siguen vigentes hasta que se resuelva.

[Modelo de actores](../docs/diagramas/01_casos_de_uso.md) · [Secciones de la ventana](../presentacion/ventana_principal.py)

### Administración del catálogo y de las cuentas

*G.6 · Página 14 del PDF*

> **[Figura 2 · PDF, página 14](./Informe_Tecnico_Grupal_Viajes_Aventura.pdf#page=14)**  
> El triángulo hueco apunta al actor general. El superadministrador puede realizar las operaciones del administrador y tiene en exclusiva la gestión de las cuentas.

El administrador revisa la agenda del guía, los costos y el rendimiento de las ventas. El vendedor registra las compras y consulta su propia actividad sin acceder a los costos internos. En Python, Usuario y Rol representan estos permisos.

[Casos de uso del equipo](../docs/diagramas/01_casos_de_uso.md) · [Permisos de usuario](../dominio/usuario.py)

### Preparación y publicación de una salida

*G.5 · Página 15 del PDF*

> **[Figura 3 · PDF, página 15](./Informe_Tecnico_Grupal_Viajes_Aventura.pdf#page=15)**  
> Los carriles separan las tareas del administrador y del guía. El círculo fino indica el inicio y el grueso marca el fin. El rombo con cruz separa o reúne alternativas excluyentes.

Reutilizar una salida conserva las ventas anteriores. Si el guía tiene otro viaje en las mismas fechas, se cambia el guía o la fecha. Antes de publicar se revisan las tarifas, los costos y el margen. La nueva salida queda con su propio precio.

[Proceso 03](../docs/diagramas/03_gestion_de_paquetes_bpmn.md) · [Catálogo](../aplicacion/servicio_catalogo.py) · [Agenda de guías](../tests/test_guias.py)

### Reserva y pago íntegro en los dos modos

*G.5 · Página 16 del PDF*

> **[Figura 4 · PDF, página 16](./Informe_Tecnico_Grupal_Viajes_Aventura.pdf#page=16)**  
> Al aceptar la oferta, el cliente conoce las entradas incluidas y el precio final. La venta se confirma si el pago está completo, el precio sigue vigente y aún hay cupos.

En modo local, SQLite valida el saldo. En modo vinculado sin red, la solicitud queda pendiente hasta que Supabase la procese. Si se pierde la respuesta, el vendedor consulta el código original antes de volver a intentar la venta.

[Proceso 04](../docs/diagramas/04_reserva_y_pago_bpmn.md) · [Confirmación local](../aplicacion/servicio_reservas.py) · [Confirmación vinculada](../aplicacion/servicio_reservas_remotas.py)

### Cancelación y devolución en modo local

*G.5 · Página 17 del PDF*

> **[Figura 5 · PDF, página 17](./Informe_Tecnico_Grupal_Viajes_Aventura.pdf#page=17)**  
> La cancelación parcial oportuna se resuelve en ventas. Si es total o se pide fuera de plazo, el administrador decide. Una solicitud pendiente conserva los cupos y bloquea una segunda petición.

La aplicación cuenta las 48 horas como dos días calendario. Si la salida ya comenzó, solo se permite rechazar. El vendedor comunica la decisión. Cada devolución se calcula al precio original y deja activos los cupos restantes.

[Proceso 06](../docs/diagramas/06_cancelacion_y_devolucion_bpmn.md) · [Regla de plazo](../aplicacion/servicio_cancelaciones.py) · [Pruebas de postventa](../tests/test_postventa.py)

### Personas y recorridos turísticos

*G.7 · Página 18 del PDF*

> **[Figura 6 · PDF, página 18](./Informe_Tecnico_Grupal_Viajes_Aventura.pdf#page=18)**  
> Usuario, Cliente y Guia heredan de Persona e implementan tipo(). El signo + identifica miembros públicos. Los puntos suspensivos representan parámetros omitidos. El rombo vacío indica agregación.

El método tipo() permite consultar la clase de persona mediante una misma operación. Paquete.agregar_destino() devuelve otra instancia con el nuevo destino al final del recorrido. Un destino puede integrar varios paquetes y cada recorrido publicado exige al menos uno.

[Clase abstracta](../dominio/persona.py) · [Paquete](../dominio/paquete.py) · [Pruebas de polimorfismo](../tests/test_persona.py)

### Salida, reserva y movimientos de dinero

*G.7 · Página 19 del PDF*

> **[Figura 7 · PDF, página 19](./Informe_Tecnico_Grupal_Viajes_Aventura.pdf#page=19)**  
> El rombo lleno indica composición. Una reserva confirmada tiene un único pago. Cada cancelación origina como máximo una devolución. Las claves foráneas de SQLite materializan las asociaciones entre registros.

SalidaCatalogo proporciona el saldo que se muestra al cotizar. La venta vuelve a validar los cupos. Reserva conserva el precio pactado y la cantidad inicial. El historial calcula cuántos cupos siguen activos al restar las devoluciones aprobadas.

[Reserva y cotización](../dominio/reserva.py) · [Pago](../dominio/pago.py) · [Cancelación](../dominio/cancelacion.py)

### Servicios que intervienen en la confirmación

*G.7 · Página 20 del PDF*

> **[Figura 8 · PDF, página 20](./Informe_Tecnico_Grupal_Viajes_Aventura.pdf#page=20)**  
> El triángulo hueco representa la herencia y las flechas discontinuas indican dependencias. ServicioReservasRemotas redefine confirmar() y delega el envío al sincronizador.

**Qué recibe la ventana.** El servicio local devuelve una Reserva una vez confirmada la transacción. La variante vinculada devuelve un ResultadoSolicitud con código y estado. La ventana debe interpretar la respuesta antes de ofrecer el comprobante. Esta diferencia limita la sustitución directa de las dos implementaciones.

El servicio de acceso exige una sesión vigente. El repositorio usa la conexión que recibe para que el pago y la reserva se registren en la misma transacción.

[Modelo de clases del equipo](../docs/diagramas/02_diagrama_de_clases.md) · [Inicio de la aplicación](../aplicacion/arranque.py)

### Servicios y repositorios por área de trabajo

*G.7 · Página 21 del PDF*

> **[Figura 9 · PDF, página 21](./Informe_Tecnico_Grupal_Viajes_Aventura.pdf#page=21)**  
> Las flechas vinculan los servicios de aplicacion/ con los repositorios de infraestructura/. Cada servicio coordina la operación y el repositorio recibe la conexión para consultar o guardar datos.

RepositorioClientes hereda obtener() e insertar() de RepositorioBase. ServicioReportes calcula la ocupación y el resultado de la salida a partir de datos agrupados. Para analizar ventas por empleado utiliza la fecha de compra.

[Repositorio base](../infraestructura/repositorio_base.py) · [Clientes](../infraestructura/repositorio_clientes.py) · [Reportes](../infraestructura/repositorio_reportes.py)

### Cardinalidades del recorrido, la compra y la postventa

*G.7 e I.8 · Página 22 del PDF*

> **[Figura 10 · PDF, página 22](./Informe_Tecnico_Grupal_Viajes_Aventura.pdf#page=22)**  
> La multiplicidad se lee junto a cada clase. Por cada instancia del otro extremo, 1 exige exactamente una, 0..1 admite ninguna o una, `0..*` permite cero o más y `1..*` exige una o más.

Cada cancelación tiene un usuario solicitante. Mientras esté pendiente puede carecer de responsable de resolución. Por eso Usuario aparece dos veces frente a Cancelacion, una con multiplicidad 1 y otra con 0..1. El vendedor de la compra sigue asociado a Reserva.

[Relaciones del modelo](../docs/diagramas/02_diagrama_de_clases.md) · [Claves foráneas y restricciones](../sqlite/esquema_local.sql)

### Del requerimiento al punto donde se comprueba

*I.8 · Página 23 del PDF*

La primera columna permite seguir cada función hasta una historia y un modelo. La última identifica el archivo de prueba en tests/ o una evidencia de revisión. Las figuras 1 y 2 corresponden a permisos y las figuras 3 a 5 a procesos.

| Requisitos | Historias y figuras | Componente principal | Prueba o evidencia |
| --- | --- | --- | --- |
| RF01–04, RF30 | H02, H03, H13, H20 · Fig. 1, 2, 6 y 8 | ServicioAcceso y ServicioUsuarios | test_acceso.py y test_atencion_cliente.py |
| RF05–08 | H04 · Fig. 2, 3, 6 y 9 | Destino y ServicioCatalogo | test_destinos.py |
| RF09–10 | H05 · Fig. 2, 3, 6 y 10 | Guia y agenda de salidas | test_guias.py |
| RF11–15, RF28 | H06, H07, H11 · Fig. 3, 6, 7, 9 y 10 | Paquete, Salida y Reserva | test_precio.py y test_paquetes_salidas.py |
| RF16–18, RF27 | H08, H16 · Fig. 1–3 y 7 | SalidaCatalogo y filtros de oferta | test_salidas_vigentes.py y test_ventana.py |
| RF19–21, RF31 | H09, H14 · Fig. 4, 7, 8 y 10 | ServicioReservas y su especialización | test_concurrencia.py y test_solicitudes.py |
| RF22, RF26, RF29 | H10, H17, H19 · Fig. 1, 6–9 | ServicioClientes y comprobante | test_atencion_cliente.py |
| RF23–24 | H10–H12, H18 · Fig. 1, 2, 5, 7, 9 y 10 | ServicioCancelaciones y ServicioReportes | test_postventa.py y test_ventana.py |
| RF25 | H13 · Fig. 1, 2 y 8 | VentanaPrincipal | test_menus.py y figuras 12 a 15 |

#### Controles transversales

RNF01–RNF06 se verifican en acceso, cifrado y repositorios. RNF07–RNF08 se observan en validaciones, concurrencia y reversión. RNF09–RNF10 se contrastan con las capas, la ventana y el tratamiento de errores HTTP. RNF11 y RNF12 se revisan mediante mediciones, instrucciones y bitácoras de H15.

> **Ejemplo de trazabilidad inversa.** El pago único de la figura 7 explica por qué H09 debe rechazar una repetición distinta con el mismo código. Se protege la confirmación de RF20 y la atomicidad de RNF08.

## 4.1.3 Planificación ágil

### Responsabilidades, decisiones y revisión cruzada

*G.9 · Página 24 del PDF*

Trabajamos con dos sprints y una etapa de cierre. El docente Nilson Guerra representó a la agencia y orientó las prioridades como Product Owner. Diego coordinó el seguimiento y los acuerdos, función equivalente a la facilitación de Scrum. Los tres integrantes desarrollaron y revisaron el producto.

| Integrante | Trabajo a su cargo | Motivo de la distribución |
| --- | --- | --- |
| Diego Lagos | Coordinación, backlog, Gantt, interfaz gráfica, historial, postventa, reportes e integración final. | La coordinación de calidad une las funciones disponibles en pantalla con la evidencia necesaria para entregar. |
| Matías Avello | SQLite, autenticación, validaciones, clientes, destinos, registro de guías, reservas y vínculo opcional. | Conviene revisar juntos permisos, persistencia y transacciones para evitar que un flujo deje datos sin proteger. |
| Francisco Aniñir | Requerimientos funcionales, casos de uso, modelo de clases, agenda, paquetes, cálculo de precios y disponibilidad. | El precio y la agenda dependen del mismo recorrido. Mantenerlos coordinados facilita revisar lo ofrecido al cliente. |

#### Acuerdos registrados en las sesiones

| Fecha | Decisión y efecto en el trabajo |
| --- | --- |
| 27/11 | Se organiza la entrevista y se distribuyen análisis, modelos y planificación. |
| 04/12 | Se revisan los primeros documentos y se inicia el núcleo seguro. El calendario se ajusta al cierre del día 18. |
| 11/12 | Se aprueba el backlog y se revisan las clases. El equipo mantiene Supabase como mejora opcional. |
| 16/12 | Se integra la ventana a los servicios y se revisa la instalación limpia. |
| 17/12 | Se acota la ampliación y se contrasta la ventana con las pruebas. |
| 18/12 | Se registra la primera venta cronometrada y la segunda instalación vinculada. |

Francisco revisó guías, menús y UML. Diego coordinó las consultas al docente y el seguimiento de entregas.

[Roles y responsabilidades](../docs/planificacion/roles.md) · [Registro de reuniones](../docs/planificacion/registro_reuniones.md)

### Historias que sostienen la operación local

*G.10 · Página 25 del PDF*

La persistencia y el acceso habilitan el catálogo. La venta depende de ese catálogo y el historial depende de una compra confirmada.

| Historia | Necesidad del usuario y beneficio | Aceptación mínima | Responsable |
| --- | --- | --- | --- |
| H01 · M | Como equipo queremos conservar los datos al salir. | Inicializar dos veces sin duplicar ni perder registros. | Matías |
| H02 · M | Como superadministrador quiero controlar las cuentas del personal. | Alta inicial única y gestión restringida por rol. | Matías |
| H03 · M | Como empleado quiero identificarme y salir de forma segura. | Clave válida, bloqueo tras tres fallos y cierre efectivo. | Matías |
| H04 · M | Como administrador quiero actualizar los destinos. | Completar el CRUD y proteger el historial. | Matías |
| H05 · M/S | Como administrador quiero evitar cruces de guías. | Validar agenda (M) y registrar guías (S). | Matías y Francisco |
| H06 · M | Como administrador quiero repetir rutas en otras fechas. | Recorrido, fecha, guía y capacidad válidos. | Francisco |
| H07 · M | Como administrador quiero cotizar con margen. | $15.000 con margen del 25 % producen $20.000. | Francisco |
| H08 · M | Como vendedor quiero ver la oferta vigente. | Excluir recorridos retirados, vencidos o agotados. | Francisco |
| H09 · M | Como vendedor quiero registrar cliente y pago. | Registrar pago y reserva juntos sin exceder la capacidad. | Matías |
| H10 · M | Como vendedor quiero consultar una compra. | Buscar por código o RUT y consultar el historial. | Diego |

> **Plan inicial.** H01–H10 se asignaron al segundo sprint. Parte del catálogo y de la venta se trasladó al cierre.

[Pruebas de tarifas y márgenes](../tests/test_precio.py) · [Pruebas de la agenda](../tests/test_guias.py)

### Postventa, entrega y mejoras de la atención

*G.10 · Página 26 del PDF*

| Historia | Necesidad del usuario y beneficio | Aceptación mínima | Responsable |
| --- | --- | --- | --- |
| H11 · M | Como vendedor quiero cancelar parte de la compra. | Parcial directa en plazo. Total o tardía sujeta a revisión local. | Diego |
| H12 · M | Como administrador quiero conocer el resultado de cada salida. | Separar ocupación, devoluciones, ingreso neto y resultado. | Diego |
| H13 · M | Como empleado quiero ver las opciones de mi rol. | Menú por rol y servicios comunes para ventana y consola. | Diego y Matías |
| H14 · S | Como vendedor quiero atender sin red y conocer el resultado al reconectar. | Pendiente sin pago ni descuento. Confirmar una sola vez al aceptar la solicitud. | Matías |
| H15 · M/S | Como equipo queremos que otra persona pueda instalar y verificar el producto. | README, pruebas y bitácora (M). Rendimiento medido (S), aún pendiente. | Diego y equipo |
| H16 · M/S | Como administrador quiero reprogramar un recorrido y encontrar fechas. | Reutilizar sin alterar ventas (M) y aplicar filtros (S). | Francisco |
| H17 · S | Como vendedor quiero actualizar el contacto de un cliente. | Respetar la identidad y consultar su historial. | Diego |
| H18 · S | Como empleado quiero ver ventas por fecha de compra. | Limitar datos al rol. Separar ventas propias y actividad general. | Diego |
| H19 · S | Como vendedor quiero entregar un respaldo de la compra. | Guardar TXT con precio y devoluciones, sin contacto privado. | Diego |
| H20 · S | Como usuario quiero cambiar mi clave sin modificar mis permisos. | Verificar la actual y confirmar la nueva. | Diego |

H13 y H15 abarcan implementación y cierre. H11, H12, H14 y H16 corresponden al cierre, junto a H17–H20 incorporadas el 17 de diciembre.

[Backlog, criterios y asignaciones](../docs/planificacion/backlog_y_sprints.md)

### Plan de iteraciones y resultados observados

*G.11 · Página 27 del PDF*

Se separó la elaboración del diseño de la programación del núcleo. El seguimiento del 11 de diciembre dejó claro que la venta completa necesitaba más integración. La prioridad pasó a consolidar SQLite antes de extender la aplicación.

#### Sprint 1 · 27 de noviembre al 3 de diciembre

| Trabajo previsto | Responsabilidad | Entregable y revisión |
| --- | --- | --- |
| #1–#2. Problema y requisitos. | Francisco y Matías | RF, RNF y reglas. Ajustes de precisión tras la revisión del 04/12. |
| #3–#5. Roles y calendario. | Diego | Responsables, backlog y Gantt. Calendario corregido el 09/12. |
| #6–#9. Modelos y datos. | Francisco y Matías | Casos de uso, clases, BPMN y modelo relacional. UML revisado el 16/12. |
| #10. Integrar el análisis. | Diego y equipo | Matriz de trazabilidad e informe unificado con #25. |

#### Sprint 2 · 4 al 10 de diciembre

| Grupo de historias | Resultado al corte y decisión |
| --- | --- |
| H01–H03 · Matías | Base y acceso completados el 06/12 en 7e8f44a. El registro de clientes de H09 quedó disponible el 10/12. |
| H04–H10 · Equipo | La venta de H09 se integró el 11/12 y los destinos el 12/12. Quedaron para el cierre la agenda, los paquetes y la consulta. |
| H13 y H15 · Diego y equipo | La ventana y la verificación reproducible continuaron en el cierre. Se mantuvo la consola para comprobar los servicios. |

#### Cierre · 11 al 18 de diciembre

Francisco integró la agenda, las tarifas, la oferta y la reutilización. Matías completó la persistencia, la venta y la sincronización. Diego consolidó historial, cancelaciones, reportes, ventana y las cuatro mejoras de atención. La distribución dejó a los tres disponibles para validar los recorridos entre módulos.

> **Criterio de término.** Una historia requiere comportamiento observable, manejo de errores, revisión de permisos y una prueba o evidencia vinculada a la versión.

### Carta Gantt y entregables del proyecto

*I.12 · Página 28 del PDF*

> **[Figura 11 · PDF, página 28](./Informe_Tecnico_Grupal_Viajes_Aventura.pdf#page=28)**  
> Cada columna representa un día entre el 27 de noviembre y el 18 de diciembre de 2026. El color indica en qué etapa comenzó cada tarea planificada. La página 27 contrasta el plan con los resultados.

El catálogo y los clientes preceden a la venta. La venta habilita las pruebas de historial, postventa y reportes. La ventana se integró el 16 de diciembre y el equipo revisó los tres perfiles el 17. El plazo para entregar informe y código en el AAI vence el 18 a las 23:00.

[Carta Gantt con fechas y responsables](../docs/planificacion/carta_gantt.md)

## 4.1.4 Implementación y persistencia

### Arquitectura y gestión de la información

*G.13 y G.15 · Página 29 del PDF*

main.py delega en ejecutar_aplicacion(). La capa de presentación recibe datos, el servicio verifica permisos y organiza la operación, el dominio aplica las reglas y los repositorios ejecutan las consultas. La ventana y la consola reutilizan el mismo servicio. En las figuras 6 a 9 se identifican las clases que implementan estas responsabilidades.

| Carpeta | Responsabilidad | Ejemplo verificable |
| --- | --- | --- |
| presentacion/ | Interacción y mensajes | ventana_principal.py selecciona las secciones de cada perfil. |
| aplicacion/ | Coordinación del caso de uso | servicio_catalogo.py comprueba la sesión antes de guardar. |
| dominio/ | Reglas y entidades | destino.py valida la entrada. salida.py calcula el precio en CLP. |
| infraestructura/ | Repositorios y protección | repositorio_clientes.py busca por índice. seguridad.py protege datos. |
| sqlite/ | Esquema y transacción | conexion_sql.py abre la conexión y aplica las claves foráneas. |

#### CRUD de destinos y límites de actualización

| Acción | Método de ServicioCatalogo | Resultado esperado |
| --- | --- | --- |
| Crear | registrar_destino() | Normalizar la ficha, validar campos y devolver el identificador. |
| Leer | obtener_destino() y listar_destinos() | Recuperar una ficha o el conjunto disponible. |
| Actualizar | modificar_destino() | Guardar datos corregidos y mantener las tarifas contratadas. |
| Retirar o borrar | retirar_destino() y eliminar_destino() | Conservar el destino referenciado. Borrar solo cuando el modo y las relaciones lo permitan. |

En paquetes también se separan edición, retiro y eliminación. La atención de clientes permite consultar y modificar el contacto. En reservas se corrigen las observaciones o se registran cancelaciones. Borrar una compra rompería su relación con el pago y el historial.

[Código fuente completo](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/tree/d22cd1e7945007f871c4a76e2057c8df7c30c931) · [Punto de entrada](../main.py) · [Pruebas de destinos](../tests/test_destinos.py)

### El último cupo y la reversión de una venta

*G.14 · Página 30 del PDF*

Supongamos que dos vendedores ven el mismo cupo libre. La consulta inicial aún no concede la plaza. Quien logra confirmar primero dentro de la transacción obtiene el cupo. El segundo vuelve a leer el saldo, incluso si las dos pantallas mostraban la misma disponibilidad.

#### Secuencia local comprobable en el código

| Paso | Decisión técnica | Efecto para la agencia |
| --- | --- | --- |
| 1. Abrir | ConexionSQL activa claves foráneas y usa BEGIN IMMEDIATE al escribir. | SQLite reserva la escritura antes de consultar el saldo. La espera predeterminada es de cinco segundos. |
| 2. Identificar | ServicioReservas valida la sesión y busca el código de operación. | Si el contenido coincide se recupera la venta previa. Una repetición con datos distintos se rechaza. |
| 3. Revalidar | Comprobar cliente, vigencia, cupos, precio e importe exacto. | Una cotización antigua no basta para vender. Si el precio cambió, hay que volver a consultarlo. |
| 4. Persistir | Insertar reserva, pago y evento en la misma conexión. | Al fallar una escritura se revierte el conjunto. El comprobante se entrega después de confirmar. |

La clave de paquete_destino protege el recorrido. La salida referencia al guía y al paquete. La reserva identifica salida, cliente y vendedor. La restricción UNIQUE sobre pago.id_reserva impide asociar dos pagos a una venta.

#### Cuando la instalación está vinculada

La aplicación guarda la solicitud cifrada y el sincronizador la envía en segundo plano. La función av_confirmar_reserva bloquea la fila de la salida con FOR UPDATE, verifica vendedor, precio y cupos y conserva el resultado para el mismo código. El estado local puede ser pendiente, confirmada o requiere revisión.

Se autoriza una instalación por proyecto de Supabase. Los proyectos independientes tienen cupos distintos. La segunda instalación acredita la repetición del flujo, sin probar una disputa remota por un cupo común.

> **Decisión de consistencia.** En modo vinculado se bloquean las cancelaciones locales. Un reembolso aplicado en una sola base dejaría saldos distintos.

[SQLite](../sqlite/conexion_sql.py) · [Esquema](../sqlite/esquema_local.sql) · [RPC de confirmación](../supabase/sql/05_operaciones_sincronizadas.sql) · [Reversión](../tests/test_rollback.py)

### Tres decisiones que se pueden revisar en Python

*G.13–G.15 · Página 31 del PDF*

Los fragmentos corresponden al código enlazado. Se conservan los nombres y la secuencia de instrucciones. Cada extracto muestra parte de su función y requiere el contexto del archivo para ejecutarse.

#### 1. Comprobar antes de insertar un destino

```python
with self.base.transaccion() as con:
    self._autorizar(con)
    destino = self._validar_destino(destino)
```

ServicioCatalogo comprueba el rol en la propia operación. Después valida el objeto, rechaza un identificador preasignado y delega el alta al repositorio. Una entrada de valor cero es válida. Un importe negativo o con decimales se rechaza.

[ServicioCatalogo.registrar_destino()](../aplicacion/servicio_catalogo.py) · [Validaciones de Destino](../dominio/destino.py)

#### 2. Consultar una ficha sin insertar el RUT en el SQL

```python
indice = self.seguridad.indice("rut", normalizar_rut(rut))
fila = self.repo.buscar_por_rut_idx(con, indice)
```

El servicio genera el índice del RUT normalizado. En el repositorio, el signo de interrogación reserva el lugar del parámetro. La consulta recibe el índice como dato separado.

```python
return con.execute("SELECT * FROM cliente WHERE rut_idx = ?", (indice,)).fetchone()
```

[ServicioClientes.buscar_por_rut()](../aplicacion/servicio_clientes.py) · [Consulta por índice](../infraestructura/repositorio_clientes.py)

#### 3. Distinguir una cancelación directa de una pendiente

```python
total = solicitud.es_total(fila["activos"])
faltan = (date.fromisoformat(fila["inicio"]) - self.hoy()).days
revision = total or faltan < ANTICIPACION_DIAS
```

Con tres plazas activas, devolver una a dos días del viaje permite resolver en el acto. Si se solicitan las tres o solo falta un día, el trámite queda pendiente. Cambiar el operador menor que por menor o igual alteraría precisamente el caso límite cubierto por la prueba de dos días.

[ServicioCancelaciones.cancelar()](../aplicacion/servicio_cancelaciones.py) · [Pruebas de los límites](../tests/test_postventa.py)

> **Aplicación funcional.** Se accede al código completo desde el [repositorio](../README.md). Tras instalar las dependencias de `requirements.txt`, el primer arranque se realiza con `python main.py --configurar`. Para iniciar la aplicación se ejecuta `python main.py`.

[Código de la aplicación](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/tree/d22cd1e7945007f871c4a76e2057c8df7c30c931) · [Punto de entrada](../main.py) · [Dependencias](../requirements.txt)

### Qué cambió después de revisar las propuestas

*I.16 · Página 32 del PDF*

Matías trabajó con ChatGPT, Diego y Francisco con Claude y Claude Code. Francisco empleó TurboScribe para transcribir la entrevista. Los diez registros distinguen aportes de análisis, cambios técnicos y evidencia. La transcripción se complementó con apuntes y revisión docente porque el audio no se cotejó por completo.

| Registro | Decisión del equipo | Cómo se contrastó |
| --- | --- | --- |
| Diego 1 | Separar al cliente del empleado y corregir fechas e identificadores. | Seis observaciones al cruzar informe, modelos y plan. |
| Diego 2 | Descartar cierres de tareas sin comprobar criterios o reasignaciones sin acuerdo. | Prueba aislada de alta inicial, acceso y creación de vendedor. |
| Diego 3 | Conservar los servicios existentes al programar la ventana. | Clon limpio, 82 pruebas con Tk y capturas por perfil. |
| Diego 4 | Corregir clave visible, RUT sin guion, hora del comprobante y aviso de bloqueo. | Prueba del aviso genérico, 120 pruebas y recorrido de tres roles. |
| Francisco 1 | Separar controles internos de los casos de uso y revisar el margen sobre ventas. | Precio de $20.000 con costo de $15.000 y margen de 25 %. |
| Francisco 2 | Revisar agenda, oferta, tarifas y un correo incorrecto en las pruebas. | Repetir pruebas tras corregir el dato y revisar la vigencia. |
| Francisco 3 | Actualizar conteos de pruebas y aclarar el plazo de cancelación. | 119 pruebas con Tk en 98903f6 y cotejo de la documentación. |
| Matías 1 | Asignar la operación al vendedor y conservar al cliente como titular de la compra. | Recorrer el caso de uso con dos cupos y una sola cuenta de empleado. |
| Matías 2 | Ajustar el esquema a SQLite y separar datos e instrucciones SQL. | 15 pruebas de H01–H03 en un entorno virtual. |
| Matías 3 | Distinguir un reintento de una venta nueva y compartir el contrato de Persona. | Pruebas de último cupo, reversión, repetición y cuatro casos de Persona. |

La IA también apoyó la redacción y el modelado de este informe. Las cifras se contrastaron con los registros de GitHub. Los fragmentos de código se compararon con los archivos del proyecto.

[Bitácora consolidada](../bitacora-ia/bitacora_ia.md) · [Registros por integrante](../bitacora-ia/)

### Resultados y límites de las pruebas registradas

*G.14 y G.15 · Página 33 del PDF*

Las cifras corresponden a ejecuciones separadas del equipo. En la revisión documental se compararon los 97 archivos Python, SQL y requirements.txt de c51333a con los de d22cd1e. Todos conservan el mismo identificador de contenido en Git.

| Fecha y versión | Prueba | Resultado registrado |
| --- | --- | --- |
| 15/12 · ad9df6f | Concurrencia y reversión en SQLite. | Dos intentos sobre el último cupo dejan una venta. Un fallo al guardar el pago deja cero escrituras parciales. |
| 16/12 · 73778af | Integración de la interfaz gráfica. | 82 pruebas aprobadas con Tk. Se comprobaron los menús según el rol. |
| 17/12 · 185a648 y de3b8c6 | Ampliación del sistema e indicador de conexión. | Se registraron 100 y 114 pruebas aprobadas en las respectivas versiones. |
| 17/12 · 98903f6 y 4ed21bb | Plazos de cancelación y aviso de bloqueo. | 119 y luego 120 de 120 aprobadas. En 4ed21bb la suite tomó 123,3 s con Python 3.14 y Tk 8.6. |
| 17/12 · c51333a | Ventana de los tres perfiles y ajuste a 680 px de alto. | 45 comprobaciones correctas en escritorio. Tras el ajuste se repitieron las 120 pruebas con éxito. |
| 18/12 · cd604a6 | Primera venta desde una copia nueva, por consola. | Un cupo por $20.000 en 11 min 30 s. La meta de 5 min se excedió en 6 min 30 s. |
| 18/12 · 1346cf0 | Sincronización en un segundo equipo y proyecto. | 12 de 12 controles. La venta con red y la pendiente al reconectar se confirmaron en 1 s cada una en esa prueba. |

#### Alcance de la evidencia

Para H14 falta reproducir el reenvío tras perder una respuesta HTTP y la disputa efectiva del último cupo remoto. También corresponde comprobar el retiro de un destino entre cotización y confirmación en ambos modos y la llegada de ese retiro al catálogo remoto.

En la primera instalación, el tiempo se concentró en la descarga por red móvil y en volver a ingresar datos en consola. Separar instalación, captura y confirmación permitiría localizar la demora. La medición de la instalación no acredita el plazo por operación definido en RNF11.

[Registro de aceptación](../README.md) · [Ventana c51333a](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/c51333a) · [Primera venta](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/27)

### Consulta de salidas disponibles para la venta

*G.14 y G.15 · Página 34 del PDF*

> **[Figura 12 · PDF, página 34](./Informe_Tecnico_Grupal_Viajes_Aventura.pdf#page=34)**  
> El vendedor consulta las fechas y el saldo de cada salida. Desde esta vista puede registrar al cliente, filtrar los resultados y comenzar una reserva. Los importes se expresan en pesos chilenos.

[Evidencias de escritorio](../docs/evidencias/README.md) · [Versión revisada](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/c51333a)

### Ocupación e ingresos de la salida

*G.14 y G.15 · Página 35 del PDF*

> **[Figura 13 · PDF, página 35](./Informe_Tecnico_Grupal_Viajes_Aventura.pdf#page=35)**  
> Administración observa tres cupos vendidos de diez. La ocupación es del 30 % y quedan siete plazas disponibles. Al descontar los costos de los $60.000 de ingreso neto, el resultado es de $8.000, como se calcula en la página 12.

[Evidencias de escritorio](../docs/evidencias/README.md) · [Cálculo del reporte](../aplicacion/servicio_reportes.py)

## 4.1.5 Acceso seguro a la solución

### Qué se verifica antes de conceder acceso

*G.17 y G.18 · Página 36 del PDF*

La cuenta de personal se valida localmente. La cuenta técnica de Supabase sirve para la sincronización y se configura por separado. Esta distinción evita que el vendedor necesite credenciales de administración de la base externa.

#### Política aplicada por la instalación

El nombre de usuario admite entre 3 y 40 caracteres con letras sin tilde, dígitos, punto, guion y guion bajo. La contraseña requiere ocho caracteres o más, una letra y un número, con un límite de 72 bytes en UTF-8. Seguridad.hashear() usa bcrypt.hashpw con bcrypt.gensalt(rounds=12). La comprobación se realiza mediante bcrypt.checkpw.

| Situación | Decisión y efecto observable |
| --- | --- |
| Primera instalación | Crear una única cuenta de superadministrador. El índice de la base y la revisión inicial impiden repetir el alta. |
| Cuenta habilitada | Una contraseña correcta abre la sesión y permite consultar las opciones asignadas. |
| Usuario desconocido o clave errónea | Mostrar un aviso genérico. Una comparación de respaldo reduce las diferencias de trabajo entre ambos casos. |
| Tercer fallo consecutivo | Bloquear durante cinco minutos. Con un reloj de prueba se comprueba el rechazo a los 299 segundos y el acceso válido a los 300. |
| Cuenta inactiva o bloqueada | Denegar acceso. El aviso visual contabiliza intentos de esa ejecución sin revelar si existe una cuenta bloqueada. |
| Fin de sesión | Después del cierre o de 900 segundos de inactividad, una operación protegida exige autenticarse de nuevo. |
| Cambio de contraseña | Comprobar la clave actual, validar confirmación y política, generar un nuevo hash y conservar los permisos. |

#### Por qué el mensaje es importante

Un aviso distinto para un nombre inexistente permitiría inferir qué cuentas están registradas. El mensaje orienta a revisar los datos y separa el diagnóstico técnico de la información que recibe el usuario.

[Acceso](../aplicacion/servicio_acceso.py) · [Usuarios](../aplicacion/servicio_usuarios.py) · [Política de clave](../dominio/usuario.py) · [bcrypt en PyPI](https://pypi.org/project/bcrypt/)

### Controles, comprobaciones y riesgos que permanecen

*I.19 · Página 37 del PDF*

Para decidir cómo proteger cada campo distinguimos qué debe comprobarse, qué necesita leerse de nuevo y qué se puede omitir. La contraseña se verifica. El contacto debe recuperarse cuando una persona autorizada atiende al cliente.

| Riesgo | Control implementado | Comprobación y riesgo residual |
| --- | --- | --- |
| Lectura de fichas | Fernet cifra nombre, apellido, RUT, teléfono y correo del cliente. También se protegen observaciones y motivos. | Revisar el registro y recuperar la ficha con su clave. Si se copian a la vez la base y el archivo de claves, se pierde confidencialidad. |
| Búsqueda y duplicación | Un índice HMAC-SHA256 con clave separada permite localizar el RUT normalizado. rut_idx es único. | El mismo RUT con o sin puntos localiza al cliente. El índice permite reconocer coincidencias y también debe protegerse. |
| Entrada inválida | Validar guion y dígito verificador del RUT, teléfono chileno y correo con dominio y extensión. SQLite recibe parámetros. | Un dato inválido se rechaza antes de grabar. El correo admite proveedores distintos de Gmail. No se interpreta texto como SQL. |
| Exposición de secretos | Claves locales separadas en .env, archivo excluido de Git. La integración usa TLS, cuenta autorizada y funciones con permisos limitados. | Conservar un respaldo protegido de las claves. Perderlas impide recuperar datos. No distribuir credenciales administrativas. |
| Red inestable | HTTPX limita conexión y espera del grupo de conexiones a 5 s y lectura y escritura a 10 s. Las lecturas admiten hasta tres intentos. | Una escritura incierta conserva su código para revisar el resultado. test_http_401.py cubre la renovación y el rechazo persistente. |

#### Tratamiento de errores y datos exportados

La aplicación traduce excepciones específicas a mensajes de operación y mantiene el detalle técnico fuera de la pantalla. El comprobante omite RUT y contacto, pero identifica al cliente y su viaje. Se debe entregar al destinatario y resguardar cualquier copia TXT.

[Seguridad](../infraestructura/seguridad.py) · [Conexión remota](../infraestructura/conexion_supabase.py) · [Pruebas de cifrado](../tests/test_cifrado.py) · [Fernet](https://cryptography.io/en/latest/fernet/)

### Cómo se evaluaron las recomendaciones de IA

*I.20 · Página 38 del PDF*

Para priorizar los ajustes consideramos qué información podía exponerse, si una operación podía repetirse y cuánto costaría reparar el error. La evidencia distingue la revisión del código de las pruebas de comportamiento.

| Riesgo revisado | Decisión razonada del equipo | Evidencia de control |
| --- | --- | --- |
| Identidad de las cuentas | Francisco detectó que el contador de bloqueo permitía inferir usuarios registrados. Diego separó el aviso de la ventana del bloqueo efectivo de la base. | La nueva prueba falló antes del ajuste. En 4ed21bb se aprobó junto al resto de la suite. El aviso se revisó en escritorio. |
| Datos del personal | Matías evitó agregar campos de contacto innecesarios a Usuario. Guia usa repr=False para que la representación automática omita su ficha. | La revisión de clases comprueba el diseño. test_guias.py verifica el almacenamiento cifrado. Ocultar la representación por sí solo sería insuficiente. |
| Integridad de la venta | Tras revisar el flujo con IA, se mantuvo un código por compra. Repetir el envío conserva la identidad de la operación. Una compra distinta necesita otro código. | test_idempotencia.py y test_rollback.py cubren repetición y reversión. Las capturas 09–11 del equipo muestran la misma respuesta al repetir la operación. |
| Credenciales de infraestructura | Se eligieron llamadas REST con TLS y autorización por equipo. El cliente utiliza una clave publicable y funciones restringidas. El esquema privado queda fuera del acceso directo. | Revisión de los scripts SQL y de los tres escenarios de test_http_401.py. La prueba en otro equipo respalda el flujo de autorización y conexión. |

#### Criterio para una nueva validación

El caso de mayor impacto pendiente es perder la respuesta después de que el servidor haya registrado el pago. En un proyecto de prueba se debe recuperar la solicitud original y verificar el mismo código, una reserva, un pago y un único descuento de cupos. Una respuesta repetida por sí sola no demuestra todo el recorrido.

[Reintento de H14](../docs/evidencias/README.md) · [Aviso](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/4ed21bb) · [Matías](../bitacora-ia/bitacora_matias_parte_3.md) · [Diego](../bitacora-ia/bitacora_diego_parte_4.md)

### Rechazo de credenciales incorrectas

*G.17 y G.18 · Página 39 del PDF*

> **[Figura 14 · PDF, página 39](./Informe_Tecnico_Grupal_Viajes_Aventura.pdf#page=39)**  
> La ventana indica que el usuario o la contraseña son incorrectos. El mensaje evita revelar si la cuenta existe y permite volver a intentarlo. La captura corresponde a los datos de prueba de escritorio de la versión c51333a.

[Evidencias originales del 17 de diciembre](../docs/evidencias/README.md) · [Servicio de acceso](../aplicacion/servicio_acceso.py)

### Permisos del superadministrador

*G.17 y G.18 · Página 40 del PDF*

> **[Figura 15 · PDF, página 40](./Informe_Tecnico_Grupal_Viajes_Aventura.pdf#page=40)**  
> La vista «Cuentas del personal» permite crear, editar y desactivar cuentas. La lista muestra el rol y el estado de los usuarios de prueba. El equipo ajustó las nueve opciones de menú a los 680 píxeles de alto de la ventana inicial.

[Evidencias originales del 17 de diciembre](../docs/evidencias/README.md) · [Gestión de cuentas](../presentacion/vista_superadministrador.py)

## Conclusión

La principal dificultad de Viajes Aventura era mantener al día la información sobre destinos, precios y reservas. Con Servicio Aventura, el vendedor puede consultar las salidas disponibles, conocer el precio por persona y recuperar una reserva con sus condiciones originales. Estas tareas antes exigían revisar y comparar varias anotaciones del cuaderno.

La distinción entre paquete y salida fue una de las decisiones de diseño más útiles para la agencia. El administrador puede reutilizar un recorrido, elegir nuevas fechas, asignar un guía y calcular el precio a partir de las entradas, los gastos y el margen previsto. Las compras anteriores conservan el precio pactado. Así, el equipo de ventas puede atender una consulta sobre un viaje anterior aunque la oferta haya cambiado.

El trabajo de modelado también orientó la estructura del código. Los diagramas de procesos nos ayudaron a identificar cuándo una venta se puede confirmar y qué cancelaciones requieren autorización. Al concentrar esas reglas en los servicios y las clases del dominio, pudimos incorporar la interfaz gráfica y reutilizar la lógica que ya funcionaba en la consola.

Las pruebas locales aportaron evidencia sobre el riesgo de sobreventa. Cuando dos solicitudes compitieron por el último cupo en SQLite, solo una se confirmó. Al provocar un fallo durante el registro del pago, la operación se revirtió sin dejar una reserva incompleta. Estos resultados respaldan la decisión de registrar la reserva y el pago en una misma transacción.

La protección de la información también influyó en el diseño. Los permisos delimitan las tareas de cada perfil, las contraseñas se verifican mediante bcrypt con sal y los datos de contacto se guardan cifrados. La revisión del inicio de sesión permitió corregir un aviso que podía revelar si una cuenta existía.

En la prueba con Supabase se confirmó una solicitud al recuperar la conexión. Queda por comprobar qué ocurre si dos equipos solicitan el último cupo o si se pierde la respuesta del servidor. Por eso distinguimos una solicitud pendiente de una reserva confirmada. Así, cualquier vendedor que retome la atención puede explicar al cliente qué viaje contrató, cuánto pagó y cuántos cupos tiene confirmados.
