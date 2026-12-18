# Trazabilidad y revisión de calidad

**TI3021 · Programación Orientada a Objeto Seguro · ES4** · Issue #10 · Responsable de calidad: Diego Lagos

La matriz relaciona los [diagramas](diagramas/README.md), la [planificación](planificacion/backlog_y_sprints.md) y el [informe técnico único](../Informe/README.md). Describe la versión de `main` del 17/12/2026, cuya suite completa de 120 pruebas se aprobó en [`4ed21bb`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/4ed21bb).

## Matriz de trazabilidad

Cada requerimiento se sigue hasta su caso de uso, su proceso BPMN, sus clases, sus tablas y su historia del backlog.

| RF | Caso de uso | BPMN | Clases | Tablas | Historia |
|---|---|---|---|---|---|
| RF01 | Iniciar sesión | — | `Usuario`, `ServicioAcceso`, `Seguridad` | `usuario` | H03 |
| RF02 | Cerrar sesión | — | `ServicioAcceso` | — | H03 |
| RF03 | Gestionar usuarios y roles | — | `Usuario`, `ServicioUsuarios` | `usuario` | H02 |
| RF04 | Gestionar usuarios y roles | — | `Usuario.puede_administrar_cuentas()` | `usuario.rol` | H02, H13 |
| RF05–RF08 | Gestionar destinos | — | `Destino.normalizado()`, `ServicioCatalogo.registrar_destino()`, `RepositorioCatalogo` | `destino` | H04 |
| RF09 | Gestionar guías | — | `Guia`, `ServicioCatalogo.registrar_guia()`, `ServicioCatalogo.listar_guias()` | `guia` | H05 |
| RF10 | Verificar agenda del guía («include») | 03 · Comprobar agenda | `Guia.esta_libre()`, `RepositorioCatalogo.agenda_guia()` | `salida.id_guia` | H05 |
| RF11 | Gestionar paquetes y programar salidas | 03 | `Paquete` | `paquete`, `paquete_destino` | H06 |
| RF12 | Combinar destinos, fechas y cupos («include») | 03 | `Salida` | `salida` | H06 |
| RF13 | Calcular precio («include») | 03 · Sumar entradas | `Paquete.calcular_entradas()` | `destino.entrada_clp` | H07 |
| RF14 | Calcular precio («include») | 03 · Aplicar margen | `Salida.calcular_precio()` | `salida` (gastos, margen, precio) | H07 |
| RF15 | Gestionar paquetes y programar salidas | — | `ServicioCatalogo` | `paquete.activo` | H06 |
| RF16 | Consultar destinos y salidas disponibles | 04 · Consultar oferta | `SalidaCatalogo.cupos_disponibles()`, `ServicioCatalogo` | `salida`, `reserva` | H08 |
| RF17 | Filtrar salidas por fecha y cupos | — | `ServicioCatalogo.filtrar_salidas()` y `ServicioCatalogo.listar_salidas_vigentes()` | `salida` | H16 |
| RF18 | Reutilizar salida («extend») | 03 · ¿Reutilizar una salida? | `ServicioCatalogo.reutilizar_salida()` | `paquete`, `salida` | H16 |
| RF19 | Confirmar reserva («include» Validar datos del cliente) | 04 · Entregar datos del cliente | `Cliente`, `ServicioClientes`, `Seguridad` | `cliente`, `reserva` | H09 |
| RF20 | Confirmar reserva («include» Registrar pago completo) | 04 · Recibir pago y confirmar cupos | `ServicioReservas.confirmar()`, `ServicioReservasRemotas.confirmar()`, `SincronizadorSupabase` | `reserva`, `pago`, `operacion_sincronizada`, `solicitud_remota` | H09, H14 |
| RF21 | Confirmar reserva | 04 | `Reserva` (vende `Usuario`) | `reserva.id_vendedor`, `solicitud_remota.id_vendedor` | H09, H14 |
| RF22 | Consultar historial | 06 · Buscar la reserva | `ServicioReservas.buscar()`, `RepositorioReservas.historial()` | `cliente.rut_idx`, `reserva.codigo` | H10 |
| RF23 | Modificar reserva o cancelar parte de los cupos, Solicitar cancelación total, Resolver cancelación total | 06 · ¿Parcial con 48 h o más? y ¿Aprueba? | `Cancelacion`, `Devolucion`, `ServicioCancelaciones` | `cancelacion`, `devolucion` | H11 |
| RF24 | Consultar historial, Consultar reservas y rendimiento | — | `RepositorioReservas.historial()`, `ServicioReportes.por_periodo()` | `reserva`, `pago`, `devolucion` | H10, H12 |
| RF25 | Operaciones por rol | 03 y 04 | `VentanaPrincipal`, `InicioSesion`, `Vista`, `VistaCuentas`, `VistaBuscarReserva`, `VistaCancelaciones`, `VistaReportes` y funciones de `presentacion/formularios_ventana.py` | Las de cada servicio | H13 |
| RF26 | Gestionar clientes | — | `ServicioClientes.actualizar_contacto()`, `VistaClientes` | `cliente` | H17 |
| RF27 | Consultar salidas | — | `SalidaCatalogo.estado_actual()` | `salida` | H16 |
| RF28 | Confirmar reserva | 04 | `Reserva` (precio contratado), `Salida` (precio al publicar) | `reserva.precio_unit_clp`, `salida.precio_clp` | H07, H11 |
| RF29 | Consultar historial | — | `ServicioReservas.comprobante()`, `RepositorioReservas.comprobante()`, `ver_texto()` | `reserva`, `pago`, `cancelacion`, `devolucion` | H19 |
| RF30 | Mi perfil | — | `ServicioUsuarios.mi_perfil()`, `ServicioUsuarios.cambiar_clave()`, `VistaPerfil` | `usuario` | H20 |
| RF31 | Consultar solicitudes | 04 | `ServicioReservasRemotas.listar_solicitudes()` | `solicitud_remota` | H14 |

La ventana permite gestionar cuentas, destinos, guías, paquetes y salidas según el rol. El vendedor registra clientes, filtra salidas, confirma ventas y consulta el historial. En modo local puede corregir observaciones y cancelar cupos. Administración resuelve las solicitudes pendientes (todas las cancelaciones totales y las parciales pedidas con menos de 48 horas de anticipación) y consulta los reportes y la actividad de los vendedores. El vendedor además actualiza el contacto de sus clientes, guarda comprobantes en TXT y consulta sus ventas. Cada usuario cambia su contraseña en «Mi perfil». En modo vinculado el vendedor consulta sus solicitudes. Solo la respuesta de Supabase confirma la venta. La consola se inicia con `python main.py --consola`.

### Verificación de RF07 y RN06

`SalidaCatalogo.se_puede_vender()` excluye los recorridos afectados. `RepositorioReservas.salida()` y `ServicioReservas._cotizar()` impiden el acceso directo a la venta por identificador. La función remota `av_confirmar_reserva` verifica la disponibilidad registrada en Supabase. Queda por ejecutar el caso de retiro y conservar la evidencia local y vinculada.

## Observaciones históricas sobre el informe base del 02/12/2026

Los nombres antiguos de esta tabla corresponden al informe inicial. Las referencias actuales se encuentran en la matriz anterior y en el informe único. La movilización continúa pendiente de aclaración.

| # | Dónde | Problema | Corrección propuesta | Quién |
|---|---|---|---|---|
| 1 | Informe, portada | Dice "Carrera: Ingeniería Informática", pero la guía dice **Analista Programador**. El docente aparece como "[Nombre del docente]". | Corregir la carrera y poner el nombre del docente. | Diego |
| 2 | Informe y casos de uso | Mantener los objetivos del usuario separados de las comprobaciones internas. | Usar los nombres de la versión 01 corregida. | Francisco |
| 3 | Informe 8.2 y Figura 4 | Habla de "DAO", `ConexionBD`, `ServicioAutenticacion` y `ReservaDAO`. El diagrama de clases y las carpetas usan `Repositorio*`, `ConexionSQL`, `ServicioAcceso` y `RepositorioReservas`. | Cambiar el texto y la Figura 4 por la versión de `docs/diagramas/02`. | Francisco |
| 4 | Salida | `entradas_clp` existe en la entidad y la tabla. | Verificado en el código y en el modelo relacional. | Matías |
| 5 | Informe, sección 9 | Solo trae los roles. La guía pide **planificación ágil** en el Informe Técnico Grupal. | Agregar el backlog, los sprints y la carta Gantt de `docs/planificacion`. | Diego |
| 6 | RF19 (movilización) | El indicador es opcional. Su significado comercial sigue pendiente. | Confirmar con el docente y revisar RF19, `SolicitudReserva.movilizacion` y `reserva.movilizacion`. | Diego |

## Lista de control de calidad

- [ ] Contrastar los IDs del informe final con la matriz y el backlog.
- [ ] Los nombres de los casos de uso son iguales en el informe y el diagrama (observación 2).
- [ ] Las clases del informe son iguales a las del repositorio (observaciones 3 y 4).
- [ ] Los diagramas se leen bien en GitHub (revisar en el navegador).
- [ ] Ortografía y formato del informe final.
- [ ] Revisar la rúbrica integrada en el AAI antes de la entrega.

## H09 y H14 · Decisión de confirmación

RF19 identifica al cliente. RF20 y RN04 exigen importe completo y disponibilidad. RF21 y RN08 mantienen al vendedor original. Según RN03, cupos disponibles = capacidad − cupos confirmados + cupos con cancelación aprobada. Una solicitud no confirmada no es un ingreso. El historial y el reporte deben contar ventas confirmadas, no solicitudes en espera.

RNF08 se aplica en cada base por separado. En modo local, SQLite guarda la venta, el pago y el evento juntos. En una instalación vinculada se guarda la solicitud cifrada, PostgreSQL decide sobre la venta y el resultado se aplica en otra transacción local. Si la respuesta se pierde, la misma referencia permite consultar el resultado por reintento. No hay una transacción distribuida ni se crea una venta nueva por un tiempo de espera. RNF10 exige informar la incertidumbre sin revelar detalles internos.

| Criterio | Evidencia y alcance |
|---|---|
| H09 y #20 | `test_concurrencia.py`, `test_rollback.py`, `test_idempotencia.py` sobre SQLite |
| H14 y #26 | `test_solicitudes.py` comprueba la cola y la aplicación local de respuestas controladas. `test_http_401.py` prueba recuperación de sesión |
| Solicitud pendiente y reconexión | En modo vinculado se mantuvieron cinco cupos durante la desconexión. Al confirmar, quedaron cuatro y los totales de reservas y pagos pasaron de tres a cuatro. [Figuras 01 a 08](evidencias/README.md#solicitud-sin-conexión) |
| Una sola venta remota | Al repetir la referencia y el contenido en `av_confirmar_reserva`, la respuesta coincidió y los totales se mantuvieron en cuatro. [Figuras 09 a 11](evidencias/README.md#reintento-sin-duplicados) |
| Revalidación | Cuando faltaron cupos o cambió el precio, la función devolvió `requiere_revision`. [Figuras 12 a 14](evidencias/README.md#revalidación-de-cupos-y-precio) |
| Instalación local independiente | Una venta redujo la disponibilidad de diez a nueve cupos sin prometer un envío posterior. [Figuras 15 a 18](evidencias/README.md#venta-en-una-instalación-exclusivamente-local) |

Se comprobó el reintento en la función remota con el mismo identificador. Quedan dos comprobaciones adicionales en Supabase, el reenvío HTTP completo tras perder una respuesta y la competencia de dos confirmaciones por el último cupo. La prueba de concurrencia local corresponde a SQLite.

## Evidencia de versiones y revisión

| Referencia | Alcance registrado |
|---|---|
| `c4ab908` | [70 pruebas automatizadas](evidencias/README.md#pruebas-automatizadas), con SQLite temporal y respuestas HTTP controladas. |
| `df4f28f` | El equipo registró 74 pruebas aprobadas, incluidas las cuatro incorporadas el 16/12. Diego comprobó la instalación y el acceso desde un clon limpio. La primera reserva cronometrada sigue pendiente en [#27](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/27). |
| `73778af` | [82 pruebas aprobadas con Tk](../README.md#evidencia-del-16122026). La ejecución sin Tk tuvo 75 aprobadas y 7 omitidas. |
| `693d113` | Francisco revisó la correspondencia entre clases y UML. El uso de `Persona.tipo()` se encuentra en `presentacion/mensajes.py`, en la función `etiqueta_persona()`. |
| `5f6dc7a` | Incluye el cambio de arranque de `4b05fd2`. Las ejecuciones de `185a648` y `de3b8c6` son posteriores. |
| `185a648` | 100 pruebas aprobadas en el equipo de Diego (Python 3.14 con Tk 8.6), con la ampliación del 17/12. |
| `de3b8c6` | Matías agregó el indicador de conexión con 14 pruebas. Francisco revisó la versión: 114 pruebas aprobadas con Tk (Python 3.12, Linux con pantalla virtual), según su [bitácora](../bitacora-ia/bitacora_francisco_parte_3.md). |
| `98903f6` | Matías agregó la validación de plazos de cancelación con 5 pruebas. Revisión de Francisco: 119 pruebas aprobadas con Tk, según su [bitácora](../bitacora-ia/bitacora_francisco_parte_3.md). |
| `4ed21bb` | Diego igualó el aviso de bloqueo de la ventana para cuentas reales e inexistentes, con 1 prueba: 120 pruebas aprobadas con Tk (Python 3.14, CachyOS). |
| `c51333a` | Validación de la ventana real con los tres roles en el equipo de Diego: 45 comprobaciones correctas. Se corrigió el inicio del superadministrador, que no cabía en 680 px; 120 pruebas aprobadas. |
| `cd604a6` | Diego cronometró la primera reserva desde un clon nuevo (#27): 11 min 30 s, sobre la meta de cinco minutos, sin errores de la aplicación. El tiempo se fue en el clonado por internet móvil y en volver a ingresar datos mal escritos en la consola. |
| `1346cf0` | Diego repitió la sincronización con Supabase (H14) en su equipo y con su propio proyecto, mediante un script de prueba escrito con IA: venta con red, venta sin red y reconexión, 12 de 12 comprobaciones correctas. |

Los comentarios de Francisco en [#8](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/8#issuecomment-7785225566), [#14](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/14#issuecomment-7785234045), [#30](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/30#issuecomment-7785240783) y [#31](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/31#issuecomment-7785245440) documentan la revisión del UML, las guías y los menús. El ensayo de defensa de [#29](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/29) sigue pendiente de registro.
