# Trazabilidad y revisión de calidad

**TI3021 · Programación Orientada a Objeto Seguro · ES4** · Issue #10 · Responsable de calidad: Diego Lagos

Esta revisión compara el informe base (02/12/2026) con los diagramas de [`docs/diagramas`](diagramas/README.md) y la planificación de [`docs/planificacion`](planificacion/backlog_y_sprints.md). El informe integrado sigue en preparación, así que esto sirve para corregirlo antes de la entrega.

## Matriz de trazabilidad

Cada requerimiento se sigue hasta su caso de uso, su proceso BPMN, sus clases, sus tablas y su historia del backlog.

| RF | Caso de uso | BPMN | Clases | Tablas | Historia |
|---|---|---|---|---|---|
| RF01 | Iniciar sesión («include» Verificar credenciales) | 04 · Acceso | `Usuario`, `ServicioAcceso`, `Seguridad` | `usuario` | H03 |
| RF02 | Cerrar sesión | — | `ServicioAcceso` | — | H03 |
| RF03 | Gestionar usuarios y roles | — | `Usuario`, `ServicioUsuarios` | `usuario` | H02 |
| RF04 | Gestionar usuarios y roles | — | `Usuario.tiene_permiso()` | `usuario.rol` | H02, H13 |
| RF05–RF08 | Gestionar destinos | — | `Destino`, `ServicioCatalogo`, `RepositorioCatalogo` | `destino` | H04 |
| RF09 | Gestionar guías | — | `Guia` | `guia` | H05 |
| RF10 | Verificar agenda del guía («include») | 03 · Comprobar agenda | `Guia.esta_libre()`, `RepositorioCatalogo.agenda_guia()` | `salida.id_guia` | H05 |
| RF11 | Gestionar paquetes y programar salidas | 03 | `Paquete` | `paquete`, `paquete_destino` | H06 |
| RF12 | Combinar destinos, fechas y cupos («include») | 03 | `Salida` | `salida` | H06 |
| RF13 | Calcular precio («include») | 03 · Sumar entradas | `Paquete.calcular_entradas()` | `destino.entrada_clp` | H07 |
| RF14 | Calcular precio («include») | 03 · Aplicar margen | `Salida.calcular_precio()` | `salida` (gastos, margen, precio) | H07 |
| RF15 | Gestionar paquetes y programar salidas | — | `ServicioCatalogo` | `paquete.activo` | H06 |
| RF16 | Consultar destinos y salidas disponibles | 04 · Listar salidas vigentes | `Salida.cupos_disponibles()`, `ServicioCatalogo` | `salida`, `reserva` | H08 |
| RF17 | Consultar destinos y salidas disponibles | — | `RepositorioCatalogo` | `salida` | H16 |
| RF18 | Reutilizar paquete («extend») | 03 · ¿Reutiliza paquete? | `ServicioCatalogo` | `paquete`, `salida` | H16 |
| RF19 | Confirmar reserva («include» Validar datos del cliente) | 04 · Ingresar cliente | `Cliente`, `ServicioClientes`, `Seguridad` | `cliente`, `reserva` | H09 |
| RF20 | Confirmar reserva («include» Revalidar cupos y Registrar pago) | 04 · Transacción | `ServicioReservas`, `RepositorioReservas`, `Pago` | `reserva`, `pago`, `operacion_sincronizada` | H09, H14 |
| RF21 | Confirmar reserva | 04 | `Reserva` (vende `Usuario`) | `reserva.id_vendedor` | H09 |
| RF22 | Consultar historial | — | `ServicioReservas.buscar()`, `RepositorioClientes` | `cliente.rut_idx`, `reserva.codigo` | H10 |
| RF23 | Modificar reserva, Solicitar cancelación total, Resolver cancelación total | — | `Cancelacion`, `Devolucion`, `ServicioCancelaciones` | `cancelacion`, `devolucion` | H11 |
| RF24 | Consultar historial, Consultar reservas y rendimiento | 04 · Consultar historial | `RepositorioReservas.historial()`, `ServicioReportes` | `reserva`, `pago`, `devolucion` | H10, H12 |
| RF25 | Todos (interfaz de los tres roles) | — | `presentacion/` | — | H13 |

**Resultado:** los 25 RF llegan a una clase, una tabla y una historia. RF02 a RF09, RF15, RF17, RF22, RF23 y RF25 no tienen BPMN. Está bien así: la guía pide BPMN para los procesos principales, como reservas y gestión de paquetes.

## Observaciones para corregir

| # | Dónde | Problema | Corrección propuesta | Quién |
|---|---|---|---|---|
| 1 | Informe, portada | Dice "Carrera: Ingeniería Informática", pero la guía dice **Analista Programador**. El docente aparece como "[Nombre del docente]". | Corregir la carrera y poner el nombre del docente. | Diego |
| 2 | Informe 8.1 y diagrama 01 | Algunos casos de uso tienen otro nombre en el informe: "Verificar cupos disponibles" en vez de "Revalidar cupos", "Calcular costo del paquete" en vez de "Calcular precio", "Consultar destinos y paquetes" en vez de "Consultar destinos y salidas disponibles" y "Gestionar paquetes turísticos (CRUD)" en vez de "Gestionar paquetes y programar salidas". | Usar los nombres del diagrama 01 en la tabla del informe. | Francisco |
| 3 | Informe 8.2 y Figura 4 | Habla de "DAO", `ConexionBD`, `ServicioAutenticacion` y `ReservaDAO`. El diagrama de clases y las carpetas usan `Repositorio*`, `ConexionSQL`, `ServicioAcceso` y `RepositorioReservas`. | Cambiar el texto y la Figura 4 por la versión de `docs/diagramas/02`. | Francisco |
| 4 | Clase `Salida` y tabla `salida` | La tabla tiene `entradas_clp` (unitario), pero la clase no tiene ese atributo. | Agregarlo a la clase o quitarlo de la tabla, porque las entradas se pueden calcular desde los destinos. | Matías |
| 5 | Informe, sección 9 | Solo trae los roles. La guía pide **planificación ágil** en el Informe Técnico Grupal. | Agregar el backlog, los sprints y la carta Gantt de `docs/planificacion`. | Diego |
| 6 | RF19 (movilización) | El significado del indicador sigue pendiente. | Preguntarle al docente en la C16 y actualizar RF19, la clase `Reserva` y la tabla `reserva`. | Diego |

## Lista de control de calidad

- [x] Los IDs de RF, RNF y RN son iguales en el informe, los diagramas y el backlog.
- [ ] Los nombres de los casos de uso son iguales en el informe y el diagrama (observación 2).
- [ ] Las clases del informe son iguales a las del repositorio (observaciones 3 y 4).
- [ ] Los diagramas se leen bien en GitHub (revisar en el navegador).
- [ ] Ortografía y formato del informe final.
- [ ] Revisar la rúbrica integrada en el AAI antes de la entrega.
