
# Viajes Aventura · Sistema de gestión de paquetes turísticos

**TI3021 · Programación Orientada a Objeto Seguro · Evaluación Sumativa 4 · INACAP**

Aplicación de escritorio desarrollada en Python para la agencia **Viajes Aventura**, orientada a la gestión de destinos, paquetes turísticos, clientes, reservas, pagos, cancelaciones y devoluciones.

Cada paquete combina uno o más destinos y se programa en salidas con fecha, punto de encuentro, guía, precio y cupos disponibles.

Los vendedores atienden a los clientes y registran sus reservas. El cliente no necesita una cuenta en el sistema. El administrador está destinado a gestionar el catálogo y el superadministrador administra las cuentas de acceso.

El sistema utiliza SQLite como base de datos local y Supabase (PostgreSQL) como base remota mediante una API REST sobre HTTPS. En modo sincronizado, las solicitudes de reserva pueden quedar pendientes sin conexión; los cupos y el registro del pago se confirman cuando Supabase acepta la operación. No existe integración con una pasarela de pagos externa.

## Integrantes y roles

| Integrante | Roles |
|---|---|
| Diego Lagos | Líder de proyecto · Responsable de calidad |
| Matías Avello | Responsable de seguridad · Responsable de datos |
| Francisco Aniñir | Responsable de datos · Responsable de calidad |

Los tres integrantes participan en la programación, revisión, documentación y defensa del sistema.

El detalle está disponible en [roles y responsabilidades](docs/planificacion/roles.md).

## Documentación

| Tema | Documento |
|---|---|
| Requerimientos funcionales | [RF01–RF25](docs/requerimientos/01_requerimientos_funcionales.md) |
| Requerimientos no funcionales y reglas de negocio | [RNF y RN](docs/requerimientos/02_requerimientos_no_funcionales.md) |
| Diagramas UML, BPMN y modelo relacional | [Diagramas](docs/diagramas/README.md) |
| Roles y responsabilidades | [Roles](docs/planificacion/roles.md) |
| Product Backlog y plan de sprints | [Backlog](docs/planificacion/backlog_y_sprints.md) |
| Carta Gantt | [Carta Gantt](docs/planificacion/carta_gantt.md) |
| Trazabilidad y revisión de calidad | [Trazabilidad](docs/trazabilidad_y_revision.md) |

## Planificación

| Iteración | Fechas | Objetivo |
|---|---|---|
| Sprint 1 · Organización y diseño | 27/11 – 03/12 | Requerimientos, modelado y planificación |
| Sprint 2 · Implementación | 04/12 – 10/12 | Base de datos, acceso seguro, catálogo y reservas |
| Cierre | 11/12 – 18/12 | Pendientes, pruebas e Informe Técnico Grupal |

**Hitos:**

- 04/12: parte teórica y planificación.
- 11/12: sesión de trabajo y revisión de avance.
- 16/12 y 17/12: clases adicionales.
- 18/12: defensas individuales y entrega del informe y código en el AAI hasta las 23:00.

## Estado del desarrollo

Estado de referencia: 12/12/2026, commit [`1b229b2`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/1b229b244382060a8e0f4937541eed712099b5e2).

| Historia | Funcionalidad | Estado |
|---|---|---|
| H01 | Base de datos SQLite y repositorios | Implementada; pruebas de integridad realizadas |
| H02 | Gestión de cuentas y roles | Implementada; validaciones individuales incorporadas |
| H03 | Inicio y cierre de sesión | Implementada |
| H04–H08 | Catálogo, destinos, guías, paquetes y precios | Esquema, repositorios y datos de ejemplo disponibles; clase Guia implementada; gestión administrativa y programación transaccional de salidas pendientes |
| H09 | Reservas y pagos | Implementada; concurrencia, rollback e idempotencia local comprobados |
| H10–H12 | Historial, cancelaciones y reportes | Pendiente de integración |
| H13 | Interfaz gráfica | Pendiente de integración |
| H14 | Sincronización con Supabase | Vinculación, catálogo, usuarios, clientes, reservas y pagos comprobados; recuperación offline/online verificada |
| H15 | Documentación y pruebas | 11 pruebas automatizadas aprobadas; documentación actualizada |
| H16 | Filtros y reutilización de paquetes | Pendiente |

### Mejoras complementarias

| Issue | Funcionalidad | Estado |
|---|---|---|
| #14 | Guías y asignaciones | Entidad, validación de contacto y detección de solapamiento implementadas; falta consultar y validar la agenda real al guardar una salida |
| #20 | Confirmación de reservas con pago completo | Pruebas de concurrencia, rollback, idempotencia y validación de importes aprobadas |
| #26 | Sincronización | Pruebas online/offline y escenarios HTTP 401 controlados realizados; criterio original de confirmación local pendiente de acuerdo |
| #27 | Datos de ejemplo | Generación y repetición comprobadas en el equipo de desarrollo; falta verificar el criterio de cinco minutos desde una copia nueva |
| #28 | Abstracción, herencia y polimorfismo | Persona, Usuario, Cliente y Guia implementadas; polimorfismo y regresión comprobados; alcance final pendiente de acuerdo |

La versión actual permite utilizar por consola el acceso, administración de cuentas, registro y búsqueda de clientes y solicitud de reservas. Los datos de ejemplo permiten probar reservas sin esperar la integración completa del catálogo. No existe integración con una pasarela de pagos externa: se registra el importe y el medio informado, no se realiza una transacción bancaria.

## Tecnologías utilizadas

| Tecnología | Propósito |
|---|---|
| Python | Lenguaje de programación |
| SQLite | Persistencia local de datos |
| Supabase / PostgreSQL | Persistencia remota y confirmación de operaciones |
| Supabase Auth | Autenticación de la cuenta técnica de sincronización |
| bcrypt | Hash de contraseñas con sal |
| cryptography | Cifrado de datos personales mediante Fernet |
| HMAC-SHA256 | Índices protegidos para búsquedas de datos |
| SHA-256 | Detección de cambios del catálogo en memoria |
| python-dotenv | Gestión de configuración privada |
| HTTPX | Comunicación con la API REST |
| SSL/TLS | Verificación segura de certificados |
| abc | Clases y métodos abstractos |
| unittest | Pruebas automatizadas |
| concurrent.futures y threading | Concurrencia y sincronización |
| tempfile | Instalaciones aisladas de prueba |
| Git y GitHub | Control de versiones y trabajo colaborativo |
| CustomTkinter | Interfaz gráfica prevista para H13 |

## Estructura del proyecto

```text
Servicio_Aventura/
│
├── aplicacion/       # Arranque y servicios de aplicación
├── dominio/          # Entidades, validaciones y excepciones
│   ├── persona.py    # Contrato abstracto
│   ├── usuario.py    # Cuenta y roles
│   ├── cliente.py    # Ficha de cliente
│   └── guia.py       # Contacto y disponibilidad (entre otros módulos)
├── infraestructura/ # Repositorios, seguridad y conexión externa
├── presentacion/     # Consola y formularios de usuario
├── sqlite/           # Esquema, conexión y cola local
├── supabase/         # Scripts SQL de la base remota
│   └── sql/          # Instalación ordenada de PostgreSQL
├── scripts/          # Herramientas de apoyo
│   └── datos_ejemplo.py
├── tests/            # Pruebas automatizadas
│   ├── test_concurrencia.py
│   ├── test_rollback.py
│   ├── test_idempotencia.py
│   ├── test_http_401.py
│   └── test_persona.py
├── docs/             # Requerimientos, diagramas y planificación
├── bitacora-ia/      # Registros individuales del uso de IA
├── Informe/         # Documentación del informe técnico
├── main.py          # Punto de entrada del sistema
├── requirements.txt # Dependencias de Python
├── .env.example     # Plantilla sin credenciales
├── .gitignore       # Exclusión de archivos privados y locales
└── README.md        # Documentación principal
```

Las carpetas `scripts/` y `tests/` incluyen `__init__.py`. Las pruebas que requieren persistencia utilizan bases temporales aisladas; las pruebas de dominio no necesitan una base de datos.

El archivo `main.py` se limita a ejecutar la aplicación. La inicialización de los componentes se realiza desde `aplicacion/arranque.py`, manteniendo la separación de responsabilidades.

## Arquitectura y programación orientada a objetos

| Capa | Responsabilidad |
|---|---|
| Presentación | Menús, formularios e interacción |
| Aplicación | Coordinación, reglas de negocio y autorización |
| Dominio | Entidades y validaciones |
| Infraestructura | Repositorios, seguridad y comunicación externa |
| Persistencia | SQLite y PostgreSQL, restricciones y transacciones |

### Abstracción, herencia y polimorfismo

`Persona`, definida mediante `ABC` y `abstractmethod`, establece el contrato `tipo()`. Usuario, Cliente y Guia lo implementan y devuelven respectivamente `usuario`, `cliente` y `guia`.

```mermaid
classDiagram
    class Persona {
        <<abstract>>
        +tipo() str*
    }
    class Usuario {
        +tipo() str
        +puede_administrar_cuentas() bool
    }
    class Cliente {
        +tipo() str
        +normalizado() Cliente
    }
    class Guia {
        +tipo() str
        +normalizado() Guia
        +esta_libre(inicio, fin, ocupaciones) bool
    }
    Persona <|-- Usuario
    Persona <|-- Cliente
    Persona <|-- Guia
```

| Concepto | Aplicación |
|---|---|
| Abstracción | Persona define un contrato común que impide instanciarla directamente |
| Herencia | Usuario, Cliente y Guia heredan de Persona |
| Polimorfismo | Las tres subclases responden de forma distinta a tipo() |
| Encapsulamiento | Entidades congeladas, detalles internos de seguridad y representación de datos personales restringida mediante repr=False |
| Separación de responsabilidades | Los servicios coordinan operaciones; los repositorios gestionan la persistencia |

Usuario representa una cuenta autenticada, sin incluir contraseñas ni hashes. DatosCuenta mantiene los datos de contacto necesarios para gestionar cuentas. Guia reutiliza los validadores de contacto, valida de uno a siete días habilitados sin duplicados y comprueba intervalos inclusivos; para la disponibilidad semanal revisa como máximo siete días. El método `esta_libre()` recibe ocupaciones como argumento, no consulta la base por sí mismo.

La entidad Guia se utiliza en la generación de datos de ejemplo. Su gestión administrativa y la consulta de la agenda real dentro de la transacción que guarda una salida permanecen pendientes (RF09, RF10 y RN07).

El [diagrama UML completo](docs/diagramas/02_diagrama_de_clases.md) distingue las clases implementadas de las previstas. La definición del alcance final debe acordarse con el equipo.

## Seguridad del sistema

### Autenticación y autorización

- Contraseñas protegidas mediante bcrypt con sal aleatoria y factor de trabajo 12.
- Validación centralizada de contraseñas antes de generar el hash.
- Política actual: mínimo de ocho caracteres, una letra y un número; máximo de 72 bytes en UTF-8 por la limitación de bcrypt. Se recomienda utilizar contraseñas largas, únicas y difíciles de adivinar.
- Ingreso de contraseñas sin mostrar su contenido; en la consola compatible de Windows se utilizan asteriscos.
- Bloqueo temporal después de tres intentos fallidos, con duración de cinco minutos.
- Expiración de sesión por quince minutos de inactividad, comprobada al solicitar operaciones protegidas.
- Validación de roles y permisos desde los servicios.
- Mensajes genéricos ante errores de autenticación.
- Cuenta técnica remota independiente de las cuentas locales.

### Protección de datos

- Cifrado de datos personales recuperables mediante Fernet.
- Índices HMAC-SHA256 para búsquedas de información protegida.
- Claves independientes para cifrado e índices, generadas localmente.
- Consultas SQL parametrizadas y validación de entradas.
- Restricciones de integridad en SQLite y PostgreSQL.
- Transacciones y rollback ante fallos.
- Creación de tablas e índices mediante `IF NOT EXISTS` y control de versiones del esquema local.
- Esquema remoto `aventura` privado, con RLS y permisos restringidos; las operaciones remotas autorizadas se realizan mediante funciones RPC.
- No se requiere una clave administrativa de Supabase ni la contraseña de PostgreSQL para ejecutar la aplicación.
- Token de renovación almacenado cifrado localmente y token de acceso mantenido en memoria.
- Solicitudes pendientes en modo sincronizado almacenadas cifradas.
- Contacto del guía cifrado antes de persistir mediante el script de ejemplo.

### Validaciones de formularios

| Campo | Validación |
|---|---|
| Nombres y apellidos | Letras y separadores admitidos; rechazo de números y símbolos no permitidos |
| RUT de cliente | Guion obligatorio y dígito verificador mediante módulo 11 |
| Teléfono | Formato chileno, normalizado con prefijo +56 |
| Correo de cliente | Formato válido y dominio Gmail obligatorio |
| Correo de usuario y guía | Formato de correo válido |
| Días habilitados del guía | De uno a siete días válidos, sin duplicados; normalizados en orden semanal |
| Fechas de salida (dominio Guia) | Fechas válidas, orden correcto, días habilitados y ausencia de solapamiento en las ocupaciones recibidas |
| Nombre de usuario | Entre 3 y 40 caracteres del conjunto permitido |
| Contraseña nueva | Política centralizada y comprobación de confirmación |
| Identificadores y cupos | Enteros positivos dentro del rango admitido |
| Pago | Medio permitido e importe exacto de la cotización |
| Observaciones | Máximo de 1000 caracteres y validación de caracteres |

Los formularios de clientes, cuentas y reservas solicitan nuevamente los campos inválidos sin perder los datos correctos ya ingresados, según el flujo implementado. El formulario de reserva permite ingresar `0` para cancelar y volver al menú antes de confirmar la operación. La extensión de la cancelación a los demás formularios y el tratamiento individual de conflictos por datos duplicados siguen pendientes.

### Manejo de errores

- Excepciones específicas según el tipo de operación y excepciones personalizadas del dominio.
- Mensajes centralizados y comprensibles, sin mostrar consultas SQL, credenciales ni trazas técnicas al usuario en los casos controlados.
- Registro técnico local de fallos de almacenamiento, comunicación y sincronización.
- Liberación controlada de recursos y rollback automático en transacciones fallidas.
- Los errores de infraestructura no se tratan como errores de formato de un campo.

### Comunicación HTTP

- Autenticación mediante Bearer Token y Publishable Key.
- Timeout de conexión de cinco segundos; lectura y escritura de diez segundos.
- Hasta tres intentos para consultas con errores recuperables y espera progresiva.
- Manejo de códigos HTTP y errores de transporte.
- Renovación anticipada de tokens y recuperación controlada ante HTTP 401: tras el primer rechazo se programa la renovación para el siguiente ciclo; si la renovación es rechazada o vuelve a ocurrir un 401, se detienen los envíos y se requiere vincular nuevamente.
- No se repiten escrituras de forma indiscriminada. Las reservas pendientes conservan su código de operación para permitir reintentos idempotentes.
- Verificación de certificados y nombre del servidor mediante TLS; nunca desactivar la verificación.

### Rendimiento y sincronización

- La revisión local de cambios se programa aproximadamente cada 30 segundos.
- La huella SHA-256 del catálogo permite omitir envíos repetidos cuando los datos no cambian.
- Si no hay cambios ni incidencias, se conserva un envío periódico de comprobación cada cinco minutos.
- La huella se actualiza después de una respuesta satisfactoria de Supabase y se mantiene únicamente en memoria; al reiniciar se vuelve a enviar el catálogo.
- Las solicitudes pendientes se procesan independientemente de que cambie el catálogo.
- Las transacciones SQLite no permanecen abiertas durante solicitudes HTTP.
- El sincronizador utiliza exclusión mutua para evitar ciclos superpuestos en la misma instancia.
- La reducción de tráfico es una mejora esperada; todavía no se dispone de mediciones de rendimiento reproducibles.

### Integridad de reservas y pagos

En modo local, `BEGIN IMMEDIATE` permite revalidar la disponibilidad dentro de la transacción que registra la reserva, el pago completo y el evento. Si falla una escritura, se revierte todo. El código único de operación permite recuperar el resultado de un reintento con los mismos datos y rechazar un código reutilizado con datos distintos. En modo vinculado, Supabase realiza sus propias validaciones y confirma la operación; no se considera confirmada una solicitud pendiente.

## Cómo ejecutar

### 1. Requisitos previos

- Python 3.11 o posterior (Python 3.13 recomendado para reproducir el entorno utilizado en el desarrollo).
- SQLite 3.37 o posterior, disponible mediante el módulo `sqlite3` de Python.
- Git y Visual Studio Code (recomendado).
- Acceso a internet para descargar el proyecto, instalar dependencias y configurar Supabase.
- Una cuenta en [Supabase](https://supabase.com/) si se utilizará la sincronización remota.

Una vez instalado, el núcleo local puede funcionar sin internet. Los comandos siguientes corresponden a Windows PowerShell.

### 2. Clonar el repositorio

```powershell
git clone https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello.git
cd Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello
```

Abrir esta carpeta en Visual Studio Code y ejecutar los comandos siguientes desde su terminal integrada (o PowerShell).

### 3. Verificar Python y SQLite

```powershell
py -0p
py -3.13 --version
py -3.13 -c "import sqlite3; print(sqlite3.sqlite_version)"
```

Si se utiliza otra versión compatible de Python, ajustar el selector de versión en los comandos de creación del entorno virtual.

### 4. Crear el entorno virtual

```powershell
py -3.13 -m venv .venv
```

Opcionalmente, activar el entorno virtual:

```powershell
.\.venv\Scripts\Activate.ps1
```

Si PowerShell impide ejecutar el script de activación, no modificar las políticas de seguridad. Los comandos de esta guía utilizan directamente el ejecutable del entorno virtual.

### 5. Instalar las dependencias

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

Comprobar que `pip check` no informa dependencias incompatibles.

### 6. Configurar el sistema por primera vez

En una instalación nueva, ejecutar:

```powershell
.\.venv\Scripts\python.exe main.py --configurar
```

El sistema genera las claves locales, el archivo privado `.env`, la carpeta `datos_locales/`, la base SQLite y su esquema.

El asistente solicita los datos de la primera cuenta:

1. Nombre de usuario.
2. Nombre completo.
3. Teléfono chileno.
4. Correo electrónico.
5. Contraseña y confirmación.

La cuenta inicial tiene el rol de superadministrador. Cada instalación debe definir sus propias credenciales; no existen credenciales predeterminadas.

**Importante:** no copiar `.env.example` como un `.env` vacío antes de ejecutar este comando. No ejecutar una reinstalación ni eliminar las claves de una instalación existente para solucionar un error.

Si solo se desea trabajar en modo local, se puede continuar directamente con el paso 11. Para utilizar la sincronización remota, completar los pasos 7 a 10 antes de registrar ventas. Una base con reservas locales previas necesita una migración antes de vincularse.

### 7. Crear un proyecto en Supabase

1. Acceder al [Dashboard de Supabase](https://supabase.com/dashboard) e iniciar sesión.
2. Seleccionar o crear una organización propia y elegir **New project**.
3. Asignar un nombre al proyecto, seleccionar la región y el plan adecuados, y definir una contraseña de base de datos segura y exclusiva.
4. Crear el proyecto y comprobar que esté disponible. Mantener habilitada la Data API para utilizar las funciones RPC del esquema `public`.

La contraseña de PostgreSQL es de administración del proyecto y no debe introducirse en la aplicación Python. No es necesario configurar una cadena de conexión directa, Session Pooler ni Transaction Pooler.

**Importante:** la arquitectura actual admite una instalación local autorizada por proyecto remoto. Cada integrante debe crear su propio proyecto de pruebas y utilizar sus propias credenciales. Los proyectos independientes no comparten datos ni cupos entre sí; no vincular dos bases locales independientes al mismo proyecto.

### 8. Crear las tablas y funciones remotas

En el proyecto recién creado, acceder a **SQL Editor** (o al editor de consultas equivalente del Dashboard).

Ejecutar los siguientes archivos en el orden indicado. Se encuentran en la carpeta `supabase/sql/` del repositorio.

| Orden | Archivo | Propósito |
|---|---|---|
| 01 | [01_usuarios_y_clientes.sql](supabase/sql/01_usuarios_y_clientes.sql) | Configuración del equipo, usuarios y clientes |
| 02 | [02_destinos_paquetes_y_salidas.sql](supabase/sql/02_destinos_paquetes_y_salidas.sql) | Destinos, guías, paquetes, recorridos y salidas |
| 03 | [03_reservas_y_pagos.sql](supabase/sql/03_reservas_y_pagos.sql) | Reservas y pagos |
| 04 | [04_cancelaciones_y_devoluciones.sql](supabase/sql/04_cancelaciones_y_devoluciones.sql) | Cancelaciones y devoluciones |
| 05 | [05_operaciones_sincronizadas.sql](supabase/sql/05_operaciones_sincronizadas.sql) | Funciones RPC, permisos, sincronización e idempotencia |
| 06 | [06_autorizar_equipo.sql](supabase/sql/06_autorizar_equipo.sql) | Plantilla de autorización; ejecutar únicamente después del paso 9 |

Para cada archivo del 01 al 05:

1. Abrir el archivo SQL correspondiente en Visual Studio Code.
2. Copiar su contenido completo.
3. En Supabase, crear una consulta nueva (**New query**).
4. Pegar el contenido y presionar **Run**. Guardar una consulta no equivale a ejecutarla.
5. Verificar que termine sin errores antes de pasar al siguiente archivo. Un resultado exitoso sin filas es normal para scripts que crean estructuras o funciones.

Si aparece un error, detener la instalación y revisar el archivo y el mensaje antes de continuar. No modificar las políticas de acceso ni ejecutar comandos destructivos para omitir errores.

Para comprobar que se crearon las tablas, ejecutar una consulta nueva:

```sql
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'aventura'
  AND table_type = 'BASE TABLE'
ORDER BY table_name;
```

El esquema `aventura` debe aparecer en la base. No agregarlo a la lista de esquemas expuestos por la Data API ni conceder acceso directo a `anon` o `authenticated`; las funciones autorizadas se encuentran en `public`.

### 9. Crear y autorizar la cuenta técnica de sincronización

Esta cuenta pertenece a Supabase Auth y es distinta del superadministrador y de los vendedores creados en la aplicación local.

1. En el mismo proyecto Supabase, acceder a **Authentication > Users**.
2. Seleccionar **Add user** y la opción de creación de usuario con correo y contraseña (**Create new user**, según la interfaz).
3. Definir un correo bajo control del responsable y una contraseña exclusiva. Confirmar la cuenta mediante el mecanismo correspondiente; si el panel ofrece **Auto Confirm User**, puede utilizarse para la cuenta técnica creada por el propietario. Comprobar que el usuario pueda autenticarse mediante correo y contraseña.
4. Copiar el identificador UUID de esa cuenta desde su ficha en **Authentication > Users**. No utilizar el identificador del proyecto, el correo ni el UUID de otra cuenta.
5. Abrir `supabase/sql/06_autorizar_equipo.sql`. Copiar la sentencia de autorización en una consulta nueva del SQL Editor del propio proyecto.
6. Quitar los comentarios de las tres líneas de la sentencia `INSERT` y reemplazar el marcador `UUID_DE_LA_CUENTA_DE_SINCRONIZACION` por el UUID de la cuenta técnica, únicamente en el editor privado de Supabase.
7. Presionar **Run** y verificar que no aparezcan errores.

No se debe modificar el archivo SQL 06 del repositorio con el UUID real. El archivo publicado debe conservar exclusivamente el marcador de ejemplo. No guardar ni compartir capturas con los datos de la cuenta.

Para comprobar la autorización sin mostrar identificadores privados:

```sql
SELECT EXISTS (
    SELECT 1
    FROM aventura.configuracion
    WHERE id = 1 AND propietario IS NOT NULL
) AS cuenta_autorizada;
```

El resultado esperado es `true`. En una instalación nueva la sentencia autoriza la cuenta elegida; en un proyecto previamente configurado, `ON CONFLICT DO NOTHING` conserva el registro existente y no sustituye al propietario. Si ya existía una autorización, el responsable debe comprobarla de manera privada antes de vincular.

### 10. Obtener los datos de conexión y vincular el equipo

En Supabase, abrir **Connect** y localizar la URL del proyecto y su Publishable Key. También se pueden consultar las claves desde **Settings > API Keys** y la URL en la configuración de la Data API, según la versión del Dashboard.

| Dato solicitado | Dónde obtenerlo |
|---|---|
| URL del proyecto | URL HTTPS del proyecto, sin agregar `/rest/v1`, `/auth/v1` ni otros sufijos |
| Publishable Key | Clave publicable del mismo proyecto, cuyo prefijo es `sb_publishable_` |
| Correo de sincronización | Cuenta técnica creada en Authentication > Users |
| Contraseña de sincronización | Contraseña definida para esa cuenta técnica |
| Usuario y contraseña locales | Superadministrador creado mediante `--configurar` |

El código espera una URL del dominio `supabase.co` y una Publishable Key moderna. No utilizar la clave `anon` heredada, una Secret Key, `service_role`, un token personal ni la contraseña de PostgreSQL.

Con la aplicación cerrada y desde PowerShell, ejecutar:

```powershell
.\.venv\Scripts\python.exe main.py --vincular-supabase
```

Introducir los datos cuando el asistente los solicite:

1. Superadministrador local.
2. Contraseña local.
3. URL del proyecto Supabase.
4. Publishable Key de Supabase.
5. Correo de sincronización.
6. Contraseña de sincronización.

Si la URL o la clave publicable ya están configuradas, el asistente reutiliza sus valores. La contraseña remota se introduce de forma protegida y no se guarda en texto plano en `.env`.

Cuando la vinculación se complete, deben aparecer mensajes equivalentes a:

```text
Equipo vinculado correctamente.
Configuración privada guardada.
Ya puedes iniciar la aplicación.
```

El asistente conserva las claves locales y guarda automáticamente la configuración de conexión en `.env`, habilita la sincronización y almacena cifrado el token de renovación en la base local. No es necesario escribir las credenciales en archivos Python ni editar manualmente `.env` en una instalación nueva.

### 11. Iniciar el sistema y crear cuentas

```powershell
.\.venv\Scripts\python.exe main.py
```

Seleccionar la opción de inicio de sesión e ingresar las credenciales de la cuenta local creada en el paso 6.

El superadministrador dispone de las siguientes opciones:

1. Listar usuarios.
2. Crear usuario.
3. Modificar usuario.
4. Desactivar usuario.
5. Cerrar sesión mediante la opción `0`.

Para crear un vendedor, elegir **2. Crear usuario**, completar los campos solicitados y seleccionar el rol **1. Vendedor**. Para crear un administrador, seleccionar **2. Administrador** en la selección de rol. Cada cuenta debe tener credenciales propias.

El vendedor dispone de registro y búsqueda de clientes, confirmación de reservas y, en modo vinculado, consulta del estado de solicitudes. El administrador puede iniciar sesión; su menú de gestión de catálogo todavía está pendiente de integración.

### 12. Comprobar la sincronización

1. Iniciar sesión como vendedor en una instalación vinculada.
2. Seleccionar **4. Estado de solicitudes**.
3. Comprobar que, después de una comunicación satisfactoria, aparezca el mensaje `Último envío completado.`
4. Registrar un cliente con datos exclusivamente de prueba.
5. Mantener la aplicación abierta y verificar que la sincronización no informe errores. En condiciones normales, los cambios se revisan aproximadamente cada 30 segundos; los fallos pueden ampliar el intervalo de reintento.
6. Consultar los totales en el SQL Editor del proyecto propio para comprobar que se reciben los registros, sin exponer datos personales:

```sql
SELECT COUNT(*) AS total_usuarios FROM aventura.usuario;
SELECT COUNT(*) AS total_clientes FROM aventura.cliente;
```

Comparar los totales antes y después del registro de prueba. El estado de sincronización corresponde a la última comunicación realizada; si no hay cambios, una desconexión puede no detectarse hasta el próximo envío periódico.

Para probar reservas y pagos debe existir una salida publicada, con fecha futura, un paquete activo y cupos disponibles en la base local. La sincronización de catálogo parte de los datos locales. No insertar salidas únicamente en Supabase esperando que aparezcan automáticamente en SQLite: el catálogo no implementa descarga bidireccional.

### 13. Consultar las opciones de ejecución

```powershell
.\.venv\Scripts\python.exe main.py --help
```

| Comando | Propósito |
|---|---|
| `main.py --configurar` | Configurar una instalación local y crear la primera cuenta |
| `main.py --vincular-supabase` | Vincular una instalación configurada al proyecto remoto autorizado |
| `main.py` | Iniciar la aplicación |
| `main.py --help` | Consultar los argumentos disponibles |

Utilizar un argumento de configuración por vez. Si el entorno virtual se activó previamente, se puede cerrar con `deactivate`.

## Generación de datos de ejemplo

La herramienta `scripts/datos_ejemplo.py` (issue #27) permite probar las reservas sin depender de la integración del catálogo. Requiere una instalación de pruebas previamente configurada mediante `main.py --configurar`, con cuenta de superadministrador y dependencias instaladas. Cerrar la aplicación principal antes de ejecutarla.

```powershell
.\.venv\Scripts\python.exe -m scripts.datos_ejemplo
```

Iniciar sesión como superadministrador y seleccionar `1. Generar datos de ejemplo` (o `0` para salir).

| Registro | Cantidad |
|---|---:|
| Destinos ficticios | 2 |
| Paquete y relaciones con destinos | 1 paquete, 2 relaciones |
| Guía con contacto cifrado | 1 |
| Salidas publicadas | 2 |

| Característica | Salida A | Salida B |
|---|---:|---:|
| Capacidad inicial | 10 cupos | 1 cupo |
| Precio por pasajero | $20.000 CLP | $20.000 CLP |
| Fecha | Hoy + 30 días | Hoy + 37 días |
| Estado | Publicada | Publicada |

Los identificadores dependen de los registros existentes y se muestran al finalizar. El precio de ejemplo corresponde a $12.000 de entradas, $2.000 de gasto variable y $1.000 de gasto fijo distribuido por pasajero, con margen sobre venta del 25 %: `15000 / (1 - 0.25) = 20000`. Este cálculo no sustituye el servicio general de precios.

El script utiliza `Guia.normalizado()`, cifra nombre, teléfono y correo y serializa los días habilitados como JSON mediante `json.dumps()`. Reutiliza los repositorios, consultas parametrizadas y una transacción. Una segunda ejecución sobre los datos de ejemplo esperados no genera duplicados. No restablece cupos vendidos ni modifica automáticamente salidas vencidas o agotadas. La idempotencia comprueba el paquete marcado y sus capacidades; no es una auditoría exhaustiva de registros modificados manualmente.

### Probar una reserva

1. Iniciar la aplicación y crear un vendedor si todavía no existe.
2. Iniciar sesión como vendedor y registrar un cliente ficticio.
3. Seleccionar la opción de confirmación de reserva, indicar una salida disponible y la cantidad.
4. Registrar el importe exacto y un medio permitido, y confirmar.
5. En modo vinculado, consultar la opción 4 hasta que el resultado sea confirmado o requiera revisión.
6. Confirmar una reserva en la salida de un cupo; intentar otra y comprobar que se rechace.

La generación y la segunda ejecución se comprobaron en el equipo de desarrollo, al igual que el rechazo de una segunda venta del último cupo. Falta cronometrar una reserva desde una copia nueva del repositorio para validar el criterio de cinco minutos de la issue #27. No utilizar datos personales reales.

## Configuración privada

El archivo `.env.example` documenta los nombres de variables utilizados por el proyecto sin contener valores privados.

| Variable | Propósito |
|---|---|
| `AVENTURA_CLAVE_CIFRADO` | Clave local de cifrado Fernet |
| `AVENTURA_CLAVE_INDICE` | Clave independiente para índices HMAC |
| `AVENTURA_SINCRONIZAR` | Habilitación del modo sincronizado |
| `SUPABASE_URL` | Dirección del proyecto remoto |
| `SUPABASE_PUBLISHABLE_KEY` | Clave publicable del proyecto |
| `SUPABASE_SSLROOTCERT` | Ruta opcional de un certificado CA adicional, cuando la instalación lo requiera |

Las claves locales se generan con `--configurar`. La configuración remota se guarda con `--vincular-supabase`. Normalmente no es necesario proporcionar un certificado adicional; la aplicación verifica TLS utilizando las autoridades de confianza del contexto SSL configurado.

No publicar `.env`, contraseñas, tokens, claves reales, UUID de autorización, referencias de proyectos personales, certificados locales, rutas privadas, bases de datos ni registros técnicos. Aunque la Publishable Key está diseñada para aplicaciones cliente, este proyecto mantiene su configuración fuera del código fuente. Una Secret Key o `service_role` nunca debe utilizarse en la aplicación cliente.

Antes de realizar un commit, comprobar qué archivos se incluirán:

```powershell
git status --short
git diff --cached --name-only
git check-ignore .env .venv/ datos_locales/ logs/ certificados/
```

El `.gitignore` no protege archivos que ya hayan sido registrados en Git. Si se publicó un secreto, informar al responsable y revocarlo o rotarlo según corresponda; eliminar el archivo en un commit posterior no borra automáticamente el historial.

## Base de datos local

La base se genera automáticamente en:

```text
datos_locales/viajes_aventura.sqlite3
```

Los esquemas se encuentran en:

```text
sqlite/esquema_local.sql
sqlite/sincronizacion_local.sql
```

La inicialización conserva los registros existentes y controla la versión del esquema. La configuración de sincronización y las solicitudes pendientes se guardan en tablas de soporte locales.

Para respaldar una instalación, cerrar la aplicación y conservar de manera segura la base y sus claves originales. No regenerar las claves para intentar recuperar registros previamente cifrados. No copiar el respaldo al repositorio ni compartirlo con otros integrantes.

## Funcionamiento sin conexión y sincronización

| Operación | Comportamiento |
|---|---|
| Inicio de sesión local | No requiere conexión con Supabase |
| Registro y consulta de clientes | Se realiza en SQLite; los cambios se envían cuando hay conexión |
| Cotización de reserva | Utiliza el catálogo y los cupos conocidos localmente |
| Reserva en modo vinculado | Guarda una solicitud local pendiente de confirmación remota |
| Confirmación remota | Supabase vuelve a validar disponibilidad, precio y permisos; registra reserva y pago de forma transaccional si procede |
| Reintento de una solicitud | Conserva el código de operación para evitar duplicar el mismo pago o reserva |
| Recuperación de conexión | El hilo de sincronización procesa las operaciones pendientes mientras la aplicación está abierta |
| Conflicto remoto | La solicitud puede quedar en estado `requiere_revision` |

En modo vinculado, una solicitud pendiente no significa que exista una reserva confirmada ni un pago registrado. No cobrar nuevamente ni crear otra solicitud para sustituir una operación cuyo resultado aún se desconoce. Revisar primero su estado y referencia.

En modo exclusivamente local, el servicio de reservas utiliza la transacción SQLite. Este modo no equivale a una venta confirmada por Supabase y no debe mezclarse con el modo remoto sin una migración adecuada.

### Estados y prueba offline

| Estado | Significado |
|---|---|
| `pendiente` | Solicitud local en espera de confirmación remota |
| `confirmada` | Reserva y pago registrado |
| `requiere_revision` | Operación que requiere revisión |

Para reproducir la prueba offline, utilizar una instalación vinculada y una salida con cupos. Desconectar internet, registrar una solicitud ficticia, comprobar su estado pendiente en la opción 4, restablecer la conexión con la aplicación abierta y verificar su confirmación. Consultar los totales de reservas y pagos en el proyecto de pruebas para confirmar la persistencia.

Esta prueba se realizó durante el desarrollo. H14 originalmente contempla confirmación local; el comportamiento actual deja la solicitud pendiente hasta la confirmación remota. La diferencia requiere acuerdo explícito con el docente.

## Solución de problemas

| Situación | Acción recomendada |
|---|---|
| Python no se reconoce | Comprobar las versiones instaladas con `py -0p` e instalar una versión compatible |
| PowerShell bloquea la activación | Utilizar `.\.venv\Scripts\python.exe` directamente |
| Faltan dependencias | Ejecutar la instalación desde `requirements.txt` y `pip check` dentro del entorno virtual |
| Instalación nueva sin configurar | Ejecutar `main.py --configurar` |
| Claves locales ausentes o incorrectas en una instalación existente | Recuperar el respaldo original; no eliminar ni regenerar las claves |
| Error al ejecutar SQL | Revisar el orden 01–05, el mensaje y el contenido completo del archivo; detenerse si hay un error |
| No se puede vincular Supabase | Comprobar la URL y Publishable Key, la confirmación de la cuenta técnica y la ejecución del SQL 06 en el mismo proyecto |
| HTTP 401 | Permitir el intento controlado de renovación; si se requiere vinculación, revisar la cuenta técnica y ejecutar el asistente de vinculación en la misma instalación |
| HTTP 403 | Revisar la autorización del equipo y los permisos de las funciones; no utilizar claves administrativas para evitar el error |
| HTTP 429 o fallo temporal de red | Respetar los tiempos de espera y reintentos; evitar iniciar solicitudes repetidamente |
| Error de certificados TLS | Comprobar fecha y hora del equipo, red y certificados de confianza; nunca desactivar TLS |
| Estado de sincronización pendiente | Mantener la aplicación abierta, restablecer internet y consultar posteriormente el estado |
| Salida no disponible | Comprobar que exista en SQLite, esté publicada, tenga fecha futura, paquete activo y cupos disponibles |
| Datos duplicados | Consultar el registro existente y corregir los datos; la base mantiene sus restricciones de unicidad |
| No existen salidas para probar | Ejecutar el módulo `scripts.datos_ejemplo` en una instalación de pruebas |
| Cupos insuficientes | Seleccionar otra salida o reducir la cantidad solicitada |
| Pago incorrecto | Ingresar el importe exacto |
| Error al importar tests o scripts | Ejecutar `python -m` desde la raíz del proyecto |

Los detalles técnicos se registran localmente cuando corresponde. Revisarlos de forma privada y compartir únicamente mensajes anonimizados si se solicita ayuda.

## Pruebas del sistema

Las pruebas automatizadas utilizan servicios reales y, cuando corresponde, SQLite temporal, cuentas ficticias y claves aleatorias. Las pruebas HTTP controlan las respuestas mediante `httpx.MockTransport`; no utilizan credenciales ni proyectos reales. La lógica de recuperación, cifrado y almacenamiento pertenece al código del proyecto.

### Archivos de pruebas

| Archivo | Objetivo | Métodos |
|---|---|---:|
| [test_concurrencia.py](tests/test_concurrencia.py) | Dos vendedores compiten por el último cupo | 1 |
| [test_rollback.py](tests/test_rollback.py) | Revertir escrituras cuando falla el pago | 1 |
| [test_idempotencia.py](tests/test_idempotencia.py) | Reintentos, conflicto de código e importe incorrecto | 2 |
| [test_http_401.py](tests/test_http_401.py) | Recuperación exitosa, 401 persistente y renovación rechazada | 3 |
| [test_persona.py](tests/test_persona.py) | Abstracción, herencia/polimorfismo, validación de guía y disponibilidad | 4 |
| **Total** | | **11** |

### Ejecutar las pruebas

Desde PowerShell, en la raíz del repositorio:

```powershell
.\.venv\Scripts\python.exe -m compileall -q main.py aplicacion dominio infraestructura presentacion sqlite scripts tests
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Pruebas individuales:

```powershell
.\.venv\Scripts\python.exe -m unittest tests.test_concurrencia -v
.\.venv\Scripts\python.exe -m unittest tests.test_rollback -v
.\.venv\Scripts\python.exe -m unittest tests.test_idempotencia -v
.\.venv\Scripts\python.exe -m unittest tests.test_http_401 -v
.\.venv\Scripts\python.exe -m unittest tests.test_persona -v
```

El 12/12/2026, el responsable de las pruebas confirmó que la suite integrada de 11 métodos finalizó correctamente (`OK`), con los resultados esperados y sin fallos reportados. La revisión de sintaxis no sustituye las pruebas de ejecución.

### Evidencias y alcance

| Comprobación | Resultado registrado durante el desarrollo |
|---|---|
| SQLite | Rollback, concurrencia y restricciones PRIMARY KEY, FOREIGN KEY, UNIQUE, NOT NULL y CHECK comprobados |
| Concurrencia local | Dos vendedores cotizaron el último cupo; una confirmación, un pago y un evento; la otra solicitud fue rechazada |
| Rollback | Fallo controlado durante el pago mediante trigger temporal; cero reservas, pagos y eventos incompletos; cupo conservado y recuperación posterior comprobada |
| Idempotencia local | Cinco ejecuciones de la misma solicitud; una reserva, un pago y un evento. Se rechazó reutilizar el código con datos distintos y una nueva venta sin cupos |
| Validación de importes | Importes inferiores y superiores rechazados; sin reservas, pagos, eventos ni descuento de cupos |
| HTTP 401 | Tres pruebas aprobadas con respuestas controladas: recuperación exitosa, bloqueo ante 401 persistente y renovación rechazada; almacenamiento cifrado del token renovado comprobado |
| Abstracción y POO | Cuatro pruebas aprobadas: abstracción, herencia, polimorfismo de Usuario, Cliente y Guia, conservación de permisos y normalización, validación y disponibilidad del guía |
| Disponibilidad del guía | Intervalos inclusivos, días habilitados, solapamientos y fechas inválidas comprobados en el dominio |
| Supabase real | Vinculación, catálogo, usuarios, clientes, reservas y pagos comprobados; rechazo de venta sin cupos y recuperación offline/online verificados |

Las comprobaciones individuales y la ejecución integrada fueron satisfactorias según la confirmación del responsable de pruebas del 12/12/2026: 11 de 11 métodos aprobados. Se conserva la distinción entre pruebas locales, respuestas HTTP controladas y operaciones comprobadas contra Supabase real. La aprobación se limita a los escenarios ejecutados y no implica una auditoría integral del sistema.

### Validación pendiente

- Repetir las pruebas de regresión al integrar nuevas funcionalidades del catálogo; conservar evidencias de ejecución.
- Medir el criterio de cinco minutos de la issue #27 desde una instalación nueva.
- Integrar la disponibilidad de Guia en la transacción de programación de salidas y probar asignaciones concurrentes e incompatibles.
- Revisar pruebas sistemáticas de bloqueo, expiración de sesión, revocación y seguridad de transporte.
- Idempotencia y concurrencia remotas, y HTTP 401 contra una instancia real de Supabase: pendientes; las respuestas HTTP controladas no sustituyen estas pruebas.
- Medir el rendimiento de la sincronización de manera reproducible.
- Acordar el alcance final y consolidar evidencias de aceptación durante H15.

Para verificar la persistencia remota sin mostrar datos personales, usar consultas de solo lectura en el proyecto de pruebas:

```sql
SELECT COUNT(*) AS total_reservas FROM aventura.reserva;
SELECT COUNT(*) AS total_pagos, COALESCE(SUM(monto_clp), 0) AS total_clp
FROM aventura.pago;
```

Utilizar exclusivamente datos ficticios. No modificar la base habitual ni compartir información privada.

## Buenas prácticas de desarrollo

- Mantener la separación de responsabilidades entre las capas del sistema.
- Reutilizar validaciones de dominio y validar nuevamente en los servicios antes de persistir.
- Utilizar consultas parametrizadas, transacciones y restricciones de integridad.
- Capturar excepciones específicas y evitar bloques vacíos que oculten errores.
- No desactivar la verificación de certificados TLS.
- Configurar timeout y reintentos controlados en las solicitudes HTTP.
- Optimizar mediante mediciones, evitando envíos innecesarios sin comprometer la consistencia.
- Utilizar dependencias legítimas y revisar su compatibilidad y vulnerabilidades.
- Mantener secretos, registros y datos de prueba fuera del repositorio.
- Revisar los cambios y comprobar su funcionamiento antes de integrarlos.
- Registrar los aportes de inteligencia artificial y las pruebas realizadas.

## Uso de inteligencia artificial

El uso de inteligencia artificial se documenta de acuerdo con RNF12, indicando qué se solicitó, qué entregó la herramienta, qué decisiones tomó el integrante y cómo se verificaron los resultados.

Los registros individuales están disponibles en:

- [Bitácoras IA del equipo](bitacora-ia/)
- [Diego · Parte 1](bitacora-ia/bitacora_diego_parte_1.md)
- [Diego · Parte 2](bitacora-ia/bitacora_diego_parte_2.md)
- [Francisco · Parte 1](bitacora-ia/bitacora_francisco_parte_1.md)
- [Matías · Parte 1](bitacora-ia/bitacora_matias_parte_1.md)
- [Matías · Parte 2](bitacora-ia/bitacora_matias_parte_2.md)
- [Matías · Parte 3](bitacora-ia/bitacora_matias_parte_3.md)

## Contexto académico

Proyecto desarrollado para la Evaluación Sumativa 4 de la asignatura Programación Orientada a Objeto Seguro, correspondiente a la carrera de Ingeniería en Informática de INACAP.

Referencias oficiales: [Python](https://docs.python.org/3/), [unittest](https://docs.python.org/3/library/unittest.html), [ABC](https://docs.python.org/3/library/abc.html), [SQLite Transactions](https://www.sqlite.org/lang_transaction.html), [HTTPX](https://www.python-httpx.org/) y, para Supabase, [API Keys](https://supabase.com/docs/guides/getting-started/api-keys), [Authentication Users](https://supabase.com/docs/guides/auth/users), [Database Functions](https://supabase.com/docs/guides/database/functions) y [Data API](https://supabase.com/docs/guides/api/creating-routes).
