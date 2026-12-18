# Servicio Aventura · Evidencias

## Issue #26

**H14 · Sincronización de reservas** | 15 de diciembre de 2026

La instalación vinculada mantuvo la solicitud pendiente sin descontar cupos mientras estuvo desconectada. Tras la reconexión se registraron una reserva y un pago de $20.000 CLP. Al repetir la operación, los totales se mantuvieron. En una instalación exclusivamente local, la venta se confirmó en el equipo.

| Comprobación | Resultado observado | Figuras |
| --- | --- | --- |
| Solicitud sin red | Pendiente, con 5 cupos disponibles | 01–05 |
| Reconexión | 4 cupos disponibles y una venta adicional | 06–08 |
| Reintento con el mismo identificador | Misma respuesta, sin duplicar la venta | 09–11 |
| Revalidación | Revisión por cupos o precio | 12–14 |
| Instalación local independiente | 10 cupos al inicio y 9 al final | 15–18 |
| Pruebas automatizadas | Tres ejecuciones con resultado OK | 19–21 |

Las capturas corresponden a pruebas de consola previas a la interfaz gráfica final. Se recortaron los resultados y se ocultaron las referencias privadas. Los números de salida que se conservan son datos de prueba.

## Solicitud sin conexión

La aplicación guardó la solicitud en el equipo y avisó que todavía no garantizaba el cupo. La consulta posterior mostró una solicitud pendiente y tres confirmadas. La disponibilidad se mantuvo en cinco.

**01 · Tres reservas, tres pagos y tres operaciones en Supabase antes de la prueba**

![Tres reservas, tres pagos y tres operaciones en Supabase antes de la prueba](01-inicio.png)

**02 · Cinco cupos disponibles al inicio**

![Cinco cupos disponibles al inicio](02-disponibilidad.png)

**03 · Aviso de guardado local sin garantía de cupo**

![Aviso de guardado local sin garantía de cupo](03-aviso.png)

**04 · Estado pendiente y aviso de reintento automático**

![Estado pendiente y aviso de reintento automático](04-pendiente.png)

**05 · Cinco cupos mientras la solicitud seguía pendiente**

![Cinco cupos mientras la solicitud seguía pendiente](05-sin-descuento.png)

## Confirmación al recuperar la conexión

La aplicación informó que completó el envío. El total de cada categoría aumentó de tres a cuatro y la disponibilidad bajó en un solo cupo.

**06 · Cuatro solicitudes confirmadas con pago registrado**

![Cuatro solicitudes confirmadas con pago registrado](06-confirmacion.png)

**07 · Cuatro cupos después de la confirmación**

![Cuatro cupos después de la confirmación](07-descuento.png)

**08 · Totales remotos después del envío**

![Totales remotos después del envío](08-totales.png)

## Reintento sin duplicados

Una segunda comprobación de los totales permite detectar cambios tras la reconexión. Para comprobar la idempotencia se repitió la operación con el mismo identificador en la base remota. La respuesta coincidió y cada total se mantuvo en cuatro. Esta comprobación corresponde a la función de base de datos y no cubre un reenvío HTTP completo.

**09 · Totales tras la nueva reconexión**

![Totales tras la nueva reconexión](09-reconexion.png)

**10 · Una reserva y un pago de $20.000 CLP para la operación consultada**

![Una reserva y un pago de $20.000 CLP para la operación consultada](10-venta.png)

**11 · Misma respuesta al repetir la operación y totales sin cambios**

![Misma respuesta al repetir la operación y totales sin cambios](11-reintento.png)

## Revalidación de cupos y precio

Ambos casos quedaron en revisión. Al finalizar las pruebas y revertir las transacciones de ensayo, se recuperaron los totales previos. El recuento final por sí solo no demuestra qué ocurrió dentro de cada transacción.

**12 · Revisión por disponibilidad insuficiente**

![Revisión por disponibilidad insuficiente](12-cupos.png)

**13 · Revisión por diferencia de precio**

![Revisión por diferencia de precio](13-precio.png)

**14 · Totales al finalizar las pruebas**

![Totales al finalizar las pruebas](14-final.png)

## Venta en una instalación exclusivamente local

Este escenario usa datos independientes. La aplicación confirmó una venta de un cupo en efectivo sin anunciar un envío posterior. La segunda salida conservó su único cupo. El contador de operaciones de SQLite es local y no demuestra un envío a Supabase.

**15 · Disponibilidad inicial de las dos salidas locales**

![Disponibilidad inicial de las dos salidas locales](15-inicio-local.png)

**16 · Confirmación local de un cupo por $20.000 CLP**

![Confirmación local de un cupo por $20.000 CLP](16-venta-local.png)

**17 · Nueve cupos en la primera salida y uno en la segunda**

![Nueve cupos en la primera salida y uno en la segunda](17-cupos-local.png)

**18 · Una reserva, un pago e integridad correcta sin errores de claves foráneas**

![Una reserva, un pago e integridad correcta sin errores de claves foráneas](18-integridad.png)

## Pruebas automatizadas

Se muestran las ejecuciones por separado porque pueden compartir casos.

**19 · Ejecución general anterior de 69 pruebas**

![Ejecución general anterior de 69 pruebas](19-pruebas.png)

**20 · Ejecución de cuatro pruebas con comprobación de idempotencia**

![Ejecución de cuatro pruebas con comprobación de idempotencia](20-idempotencia.png)

**21 · Pruebas de solicitudes en SQLite temporal**

La ejecución de tres pruebas terminó con resultado OK en 6,234 segundos. El caso añadido comprueba que el contenido almacenado no se interpreta directamente como JSON y que se recuperan el código y la salida mediante descifrado. También verifica que la solicitud siga pendiente, sin generar una reserva, registrar un pago ni descontar el cupo.

![Resultado de tres pruebas en 6,234 segundos](21-solicitudes.png)

### Ejecución completa del commit `c4ab908`

En una copia limpia con un entorno virtual y las dependencias de `requirements.txt`, se ejecutó `python -m unittest discover -s tests`. El resultado fue **70 pruebas aprobadas en 52,574 segundos**. La figura 19 corresponde a la ejecución anterior. Esta verificación automatizada no utilizó Supabase real.

```text
Ran 70 tests in 52.574s

OK
```

## Alcance de la evidencia

La última captura muestra el resultado conjunto. El encabezado está recortado y no identifica los tres casos por nombre. Para revisar las comprobaciones y repetirlas desde la raíz del proyecto, consulta [test_solicitudes.py](../../tests/test_solicitudes.py) y ejecuta lo siguiente con el entorno virtual activo.

```powershell
python -m unittest tests.test_solicitudes -v
```

La prueba usa SQLite temporal y respuestas controladas. La ejecución general de 69 pruebas es anterior a la incorporación del caso de cifrado. Las capturas no identifican el commit probado ni miden el tiempo de sincronización.

## Segunda instalación vinculada (18/12/2026)

Diego repitió la prueba en su equipo, con **su propio proyecto de Supabase** y una instalación limpia del commit [`1346cf0`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/1346cf0) (CachyOS, Python 3.14.10). La ejecutó con un script de prueba escrito con IA que usa los mismos servicios que la consola (`ServicioReservasRemotas` y `SincronizadorSupabase`) y apaga y vuelve a prender el WiFi con `nmcli`. Resultado: **12 de 12 comprobaciones correctas**. No hay capturas; el resultado queda en el registro del script, con hora y código de cada venta.

| Comprobación | 15/12 · consola con capturas (evidencia registrada por Matías en `ba09dfb`) | 18/12 · script en el equipo de Diego, con otro proyecto |
| --- | --- | --- |
| Venta con conexión | Tres reservas confirmadas antes de la prueba (figura 01) | Supabase la confirmó en 1 s; cupos de 10 a 9 |
| Solicitud sin red | Pendiente, sin descontar cupos (5 y 5) | Pendiente, sin descontar cupos (9 y 9) ni registrar la venta en el equipo |
| Reconexión | Confirmada; 4 cupos y una venta adicional en Supabase | Supabase la confirmó en 1 s; cupos de 9 a 8 |
| Sin duplicar | Reintento con el mismo identificador en la función remota: misma respuesta y mismos totales (figuras 09–11) | Una reserva y un pago por venta en la base local (de 1 a 2). El total del proyecto remoto no se anotó |
| Revalidación por cupos o precio | `requiere_revision` (figuras 12–14) | No se probó |
| Instalación exclusivamente local | 10 cupos al inicio y 9 al final (figuras 15–18) | Medida aparte en la #27: primera reserva en 11 min 30 s |

El primer intento de vincular respondió HTTP 403 porque la sentencia del SQL 06 seguía comentada: Supabase la ejecuta sin error, pero no autoriza la cuenta. Tras insertar la autorización, la vinculación funcionó. Siguen pendientes la pérdida de la respuesta HTTP y dos confirmaciones simultáneas por el último cupo en Supabase.

## Issues #11 y #12 · Ventana gráfica por rol (H13)

**Alcance de las capturas.** Estas imágenes documentan la versión del 16/12. Falta capturar y validar las operaciones gráficas agregadas el 17/12, incluida la confirmación de contraseña.

**16 de diciembre de 2026.** Las figuras 22 a 25 son capturas de la ventana real (`python main.py --ventana`), abierta sobre una base SQLite temporal con los datos de `scripts/datos_ejemplo.py`, una venta de 3 cupos a $20.000 CLP y una solicitud de cancelación total. La misma secuencia está automatizada en [test_ventana.py](../../tests/test_ventana.py). Los nombres, RUT y correos son ficticios.

| Comprobación | Resultado observado | Figura |
| --- | --- | --- |
| Clave incorrecta | Aviso genérico y campo de contraseña vacío | 22 |
| Vendedor | Solo ve «Salidas disponibles» y «Buscar reserva». El RUT escrito con puntos encuentra la reserva | 23 |
| Administrador | Seis opciones de catálogo, cancelaciones y reportes. La salida con 3 de 10 cupos marca 30 % de ocupación | 24 |
| Superadministrador | Opción «Cuentas» con crear, editar, guardar y desactivar | 25 |

**22 · Inicio de sesión rechazado con el aviso genérico**

![Inicio de sesión rechazado con el aviso genérico](22-ventana-inicio-sesion.png)

**23 · Vendedor: búsqueda por RUT con puntos**

![Vendedor: búsqueda por RUT con puntos](23-ventana-vendedor-busqueda.png)

**24 · Administrador: reporte por período**

![Administrador: reporte por período](24-ventana-administrador-reporte.png)

**25 · Superadministrador: cuentas del personal**

![Superadministrador: cuentas del personal](25-ventana-superadministrador-cuentas.png)

Las capturas se tomaron en Linux con un Python que trae su propio Tk. Por eso la letra se ve pixelada; en Windows se ve con la fuente del sistema.

## Ventana con el diseño final (17/12/2026)

Capturas de la ventana real con el diseño negro con naranjo, a 1100×680 (el tamaño con que se abre), en el equipo de Diego (CachyOS, Python 3.14 con Tk 8.6) y con una base temporal de datos ficticios. Corresponden a `main` en `c51333a`. Las figuras 22 a 25 muestran el diseño anterior de `73778af`.

**26 · Inicio de sesión rechazado con el aviso genérico**

![Inicio de sesión rechazado con el aviso genérico](26-final-inicio-sesion-rechazado.png)

**27 · Superadministrador: inicio con una opción por sección**

![Inicio del superadministrador](27-final-inicio-superadministrador.png)

**28 · Superadministrador: cuentas del personal**

![Superadministrador: cuentas del personal](28-final-superadministrador-cuentas.png)

**29 · Administrador: reporte por período**

![Administrador: reporte por período](29-final-administrador-reporte.png)

**30 · Vendedor: salidas disponibles para vender**

![Vendedor: salidas disponibles](30-final-vendedor-salidas-disponibles.png)

**31 · Vendedor: comprobante interno de una reserva**

![Vendedor: comprobante interno](31-final-vendedor-comprobante.png)
