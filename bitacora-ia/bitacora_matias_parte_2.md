# Bitácora IA

## Resumen

| # | Fecha | Quién | Para qué se usó la IA | Issues | Commits |
|---|---|---|---|---|---|
| 5 | 06/12/2026 | Matías Avello | Implementar y revisar la base SQLite, la gestión de cuentas y el acceso seguro (H01–H03), y preparar la comunicación con Supabase | #2 (relacionada: #9) | [7e8f44a](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/7e8f44a1a4ba4e9c1c7c079128756952e1c8a532) |

---

## Registros

### 5 · 06/12/2026 · Implementación del núcleo local y revisión de seguridad (parte 2)

| | |
|---|---|
| **Fecha** | 06/12/2026. |
| **Quién la usó** | Matías Avello. |
| **Herramienta y modelo** | ChatGPT (OpenAI). La versión exacta del modelo utilizado en el desarrollo no quedó registrada. |
| **Qué se le pidió** | Le pedí que revisara el repositorio, el backlog y el modelo relacional para desarrollar las historias H01, H02 y H03 que tengo asignadas. Solicité el código completo separado por archivo, con validaciones, excepciones específicas, protección contra inyecciones SQL, control de sesiones e intentos fallidos. También pedí preparar la comunicación HTTP con Supabase, considerando timeout, reintentos, códigos de respuesta y las buenas prácticas de seguridad indicadas por el profesor. |
| **Qué entregó** | Entregó el esquema SQLite con las 11 tablas de negocio y una tabla de soporte para sincronización, la conexión local con transacciones y rollback, los repositorios y los servicios de acceso y gestión de cuentas. Incorporó bcrypt con sal para contraseñas, cifrado Fernet e índices HMAC para datos personales, permisos por rol, bloqueo de cinco minutos tras tres intentos fallidos y expiración de sesión por quince minutos de inactividad. Preparó una consola temporal y el módulo de comunicación HTTP con timeout, manejo de códigos de estado, reintentos controlados, renovación de token mediante un mecanismo previsto para HTTP 401 y verificación TLS. |
| **Qué se cambió o descartó, y por qué** | Revisé las propuestas y pedí que se ajustaran a las indicaciones del profesor. Se utilizó `CREATE TABLE IF NOT EXISTS` y `CREATE INDEX IF NOT EXISTS` en lugar de `CREATE OR REPLACE TABLE`, que SQLite no admite, para evitar recrear tablas y conservar los datos. Se reemplazaron las consultas SQL construidas dinámicamente por consultas fijas y parametrizadas. Se eliminaron los `pass` innecesarios de las excepciones personalizadas y se mantuvo la captura de excepciones específicas, sin ocultar fallos ni desactivar la verificación de certificados con `verify=False`. También decidí dejar `main.py` como punto de entrada y trasladar la inicialización a `aplicacion/arranque.py`. Incorporé los archivos al repositorio sin sustituir las tareas exclusivas de mis compañeros. La sincronización efectiva de H14 quedó pendiente para priorizar el funcionamiento local. |
| **Cómo se probó** | Solicité a la IA que revisara el código publicado en la rama `main` y lo ejecutara en un entorno virtual. La IA informó que las 15 pruebas automatizadas pasaron y que los 19 archivos principales comprobados coincidían con el commit publicado. Reportó pruebas de creación y reutilización de SQLite, conservación de registros, rollback, consultas parametrizadas, permisos, hash con sal, bloqueo y expiración de sesión. También informó un recorrido por consola con cuentas ficticias: creación del superadministrador, registro de un vendedor, inicio y cierre de sesión y reinicio del programa. Las respuestas HTTP, los fallos de conexión y la renovación de token se probaron mediante simulaciones. Queda pendiente repetir las pruebas en mi computador, subir el archivo de pruebas al repositorio y verificar la conexión real y la sincronización con Supabase. |
| **Issue o commit** | Mi aporte se relaciona con la issue #2 (requerimientos no funcionales) por los controles de seguridad y el manejo de errores, y con la issue #9 por la implementación del modelo relacional. El código de H01–H03 y la preparación de la comunicación HTTP quedaron publicados en el commit [7e8f44a](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/7e8f44a1a4ba4e9c1c7c079128756952e1c8a532). |
