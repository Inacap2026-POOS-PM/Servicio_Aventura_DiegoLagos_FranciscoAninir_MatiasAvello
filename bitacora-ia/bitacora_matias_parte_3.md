# Bitácora IA

## Resumen

| # | Fecha | Quién | Para qué se usó la IA | Issues | Commits |
|---|---|---|---|---|---|
| 7 | 10–12/12/2026 | Matías Avello | Registro seguro de clientes, reservas y pagos, sincronización y pruebas de integridad | #19, #20, #26, #27 | [d18b256](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/d18b256), [11a50c2](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/11a50c2), [17e05f8](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/17e05f8), [1309264](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/1309264), [236fe68](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/236fe68), [b8213ec](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/b8213ec) |
| 8 | 12/12/2026 | Matías Avello | Implementar abstracción, herencia y polimorfismo; validar disponibilidad de guías y actualizar UML | #8, #14, #28 | [b8213ec](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/b8213ec), [996fa35](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/996fa35), [1b229b2](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/1b229b2) |

---

## Registros

### 7 · 10–12/12/2026 · Reservas, sincronización y pruebas de integridad (parte 3)

| | |
|---|---|
| **Fecha** | 10–12/12/2026. |
| **Quién la usó** | Matías Avello. |
| **Herramienta y modelo** | ChatGPT (OpenAI). La versión exacta de cada sesión no quedó registrada. |
| **Qué se le pidió** | Apoyo para registrar clientes con RUT validado y datos protegidos, confirmar reservas con pago completo, integrar Supabase y comprobar concurrencia, rollback, idempotencia y recuperación ante fallos de conexión y HTTP 401. |
| **Qué entregó** | Servicios y formularios de clientes y reservas, vinculación segura mediante REST, cola local de solicitudes, revalidación transaccional de cupos, renovación controlada de sesión, optimización de envíos del catálogo mediante SHA-256 y un script idempotente con datos de ejemplo. También propuso pruebas automatizadas aisladas. |
| **Qué se cambió o descartó, y por qué** | Mantuve REST sobre HTTPS en vez de una conexión directa a PostgreSQL para evitar distribuir credenciales administrativas. En modo vinculado, las solicitudes sin internet quedan pendientes hasta su confirmación remota, evitando vender cupos sin validación definitiva. Conservé las claves fuera del repositorio y la validación TLS activa. Añadí cancelación del formulario antes de confirmar y evité reintentos infinitos ante HTTP 401. |
| **Cómo se probó** | Ejecuté pruebas locales de concurrencia, rollback e idempotencia: solo una venta del último cupo, ninguna escritura parcial ante un fallo controlado y una única reserva y pago tras cinco reintentos. Generé datos de ejemplo dos veces y comprobé que no se duplicaran. Registré reservas online y offline, verifiqué la confirmación al recuperar internet y consulté los registros de Supabase. Ejecuté los tres escenarios HTTP 401 con respuestas controladas y confirmé la recuperación y el bloqueo cuando correspondía. La suite integrada de 11 pruebas obtuvo los resultados esperados, incluido el rechazo de importes incorrectos sin descontar cupos. La prueba cronometrada de la #27 y las comprobaciones de concurrencia e idempotencia remotas se mantienen fuera de este resultado. |
| **Issue o commit** | #19, #20, #26 y #27; commits indicados en el resumen. La diferencia entre confirmación local y remota de H14 requiere acuerdo con el docente. |

### 8 · 12/12/2026 · Abstracción, herencia, polimorfismo y disponibilidad de guías

| | |
|---|---|
| **Fecha** | 12/12/2026. |
| **Quién la usó** | Matías Avello. |
| **Herramienta y modelo** | ChatGPT (OpenAI). |
| **Qué se le pidió** | Revisar las observaciones del docente sobre el UML e implementar una clase abstracta Persona, herencia y polimorfismo en Usuario, Cliente y Guia, conservando las funcionalidades existentes. |
| **Qué entregó** | La clase Persona con `tipo()` abstracto, las tres subclases concretas y validaciones de Guia para contacto, días habilitados y solapamientos. Adaptó el script de ejemplo para utilizar Guia y propuso pruebas de POO. Actualizó el UML con las composiciones Reserva–Pago y Cancelacion–Devolucion, las relaciones reales de los repositorios y el alcance pendiente. |
| **Qué se cambió o descartó, y por qué** | Evité duplicar validadores de contacto y agregar datos personales innecesarios al objeto Usuario. Utilicé `dataclass(frozen=True, repr=False)` en Guia y mantuve su persistencia cifrada. Separé la validación del dominio de la consulta de agenda: el servicio de catálogo deberá verificar las ocupaciones reales dentro de la transacción de programación de salidas. No modifiqué los esquemas SQLite ni Supabase. |
| **Cómo se probó** | Ejecuté las cuatro pruebas de `tests.test_persona` y confirmé la abstracción, la herencia y el polimorfismo de las tres clases, los permisos, la normalización de datos y la detección de fechas incompatibles. Ejecuté también la suite integrada: las 11 pruebas fueron satisfactorias. La validación de disponibilidad se comprobó en el dominio; la integración de la agenda real en el catálogo todavía está pendiente. |
| **Issue o commit** | #8, #14 y #28; [b8213ec](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/b8213ec), [996fa35](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/996fa35) y [1b229b2](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/1b229b2). |
