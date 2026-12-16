# Trazabilidad y revisión de calidad

**TI3021 · Programación Orientada a Objeto Seguro · ES4** · Issue #10 · Responsable de calidad: Diego Lagos

La matriz relaciona los requisitos con los [diagramas](diagramas/README.md) y la [planificación](planificacion/backlog_y_sprints.md). Las observaciones sobre el informe base del 02/12/2026 se conservan para contrastarlas con el [borrador integrado](../Informe/README.md) y el documento final.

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
| RF18 | Reutilizar salida («extend») | 03 · ¿Reutiliza paquete? | `ServicioCatalogo.reutilizar_salida()` | `paquete`, `salida` | H16 |
| RF19 | Confirmar reserva («include» Validar datos del cliente) | 04 · Entregar datos del cliente | `Cliente`, `ServicioClientes`, `Seguridad` | `cliente`, `reserva` | H09 |
| RF20 | Confirmar reserva («include» Registrar pago completo) | 04 · Recibir pago y confirmar cupos | `ServicioReservas.confirmar()`, `ServicioReservasRemotas.confirmar()`, `SincronizadorSupabase` | `reserva`, `pago`, `operacion_sincronizada`, `solicitud_remota` | H09, H14 |
| RF21 | Confirmar reserva | 04 | `Reserva` (vende `Usuario`) | `reserva.id_vendedor`, `solicitud_remota.id_vendedor` | H09, H14 |
| RF22 | Consultar historial | — | `ServicioReservas.buscar()`, `RepositorioReservas.historial()` | `cliente.rut_idx`, `reserva.codigo` | H10 |
| RF23 | Modificar reserva o cancelar parte de los cupos, Solicitar cancelación total, Resolver cancelación total | — | `Cancelacion`, `Devolucion`, `ServicioCancelaciones` | `cancelacion`, `devolucion` | H11 |
| RF24 | Consultar historial, Consultar reservas y rendimiento | — | `RepositorioReservas.historial()`, `ServicioReportes.por_periodo()` | `reserva`, `pago`, `devolucion` | H10, H12 |
| RF25 | Todos (interfaz de los tres roles) | — | Consola: `presentacion/consola_acceso.py`. Ventana: `VentanaPrincipal`, `InicioSesion`, `Vista` | — | H13 |

La matriz distingue la cobertura prevista de la implementación. La consola cubre todas las operaciones; la ventana gráfica (`--ventana`) cubre el inicio de sesión, el menú por rol y las consultas. El estado de H01–H16 se detalla en el README.

## Observaciones históricas sobre el informe base del 02/12/2026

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

La prueba de reintento se hizo en la función remota. Quedan pendientes el reenvío HTTP completo tras perder la respuesta y dos confirmaciones concurrentes por el último cupo en Supabase. Las cuatro pruebas incorporadas el 16/12 quedan pendientes de ejecución. La [ejecución de 70 pruebas](evidencias/README.md#pruebas-automatizadas) corresponde a `c4ab908` y utilizó SQLite temporal y respuestas controladas.
