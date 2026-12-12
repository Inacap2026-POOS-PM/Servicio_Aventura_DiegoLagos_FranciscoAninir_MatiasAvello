
# Viajes Aventura · Sistema de gestión de paquetes turísticos

**TI3021 · Programación Orientada a Objeto Seguro · Evaluación Sumativa 4 · INACAP**

Aplicación de escritorio desarrollada en Python para la agencia **Viajes Aventura**, orientada a la gestión de destinos, paquetes turísticos, clientes, reservas, pagos, cancelaciones y devoluciones.

Cada paquete combina uno o más destinos y se programa en salidas con fecha, punto de encuentro, guía, precio y cupos disponibles.

Los vendedores atienden a los clientes y registran sus reservas. El cliente no necesita una cuenta en el sistema. El administrador está destinado a gestionar el catálogo y el superadministrador administra las cuentas de acceso.

El sistema utiliza SQLite como base de datos local y Supabase (PostgreSQL) como base remota mediante una API REST sobre HTTPS.

En modo sincronizado, las solicitudes de reserva pueden quedar pendientes sin conexión. Los cupos y el registro del pago se confirman cuando Supabase acepta la operación.

No existe integración con una pasarela de pagos externa. El sistema registra el importe y el medio de pago informado, pero no realiza transacciones bancarias.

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

| Historia | Funcionalidad | Estado |
|---|---|---|
| H01 | Base de datos SQLite y repositorios | Implementada; pruebas de integridad realizadas |
| H02 | Gestión de cuentas y roles | Implementada; validaciones individuales incorporadas |
| H03 | Inicio y cierre de sesión | Implementada |
| H04–H08 | Catálogo, destinos, guías, paquetes y precios | Esquema, repositorios y datos de ejemplo disponibles; gestión administrativa pendiente de integración |
| H09 | Reservas y pagos | Implementada; concurrencia, rollback e idempotencia local comprobados |
| H10–H12 | Historial, cancelaciones y reportes | Pendiente de integración |
| H13 | Interfaz gráfica | Pendiente de integración |
| H14 | Sincronización con Supabase | Vinculación, sincronización de catálogo, usuarios, clientes, reservas y pagos comprobadas; recuperación offline y online verificada |
| H15 | Documentación y pruebas | En desarrollo; pruebas automatizadas incorporadas |
| H16 | Filtros y reutilización de paquetes | Pendiente |

### Mejoras complementarias

| Issue | Funcionalidad | Estado |
|---|---|---|
| #20 | Confirmación de reservas con pago completo | Implementada; pruebas principales realizadas y validación final pendiente |
| #27 | Generación de datos de ejemplo | Implementada y comprobada; pendiente verificar el criterio de instalación nueva en menos de cinco minutos |
| #28 | Abstracción, herencia y polimorfismo | Clase Persona y subclases Usuario y Cliente incorporadas; pruebas de regresión y coordinación UML pendientes |

La versión actual permite utilizar mediante consola las funcionalidades de acceso, administración de cuentas, registro y búsqueda de clientes y solicitud de reservas.

La generación de datos de ejemplo permite comprobar el funcionamiento de las reservas sin esperar la integración completa del catálogo.

Las funcionalidades pendientes se incorporarán según la planificación del proyecto y el alcance acordado por el equipo.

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
| abc | Definición de clases y métodos abstractos |
| unittest | Pruebas automatizadas |
| concurrent.futures | Ejecución concurrente de pruebas |
| threading | Sincronización y control de concurrencia |
| tempfile | Creación de instalaciones temporales para pruebas |
| Git y GitHub | Control de versiones y trabajo colaborativo |
| CustomTkinter | Interfaz gráfica prevista para H13 |

## Estructura del proyecto

```text
Servicio_Aventura/
│
├── aplicacion/       # Arranque y servicios de aplicación
├── dominio/          # Entidades, validaciones y excepciones
├── infraestructura/ # Repositorios, seguridad y conexión externa
├── presentacion/     # Consola y formularios de usuario
├── sqlite/           # Esquema, conexión y cola local
├── supabase/         # Scripts SQL de la base remota
│   └── sql/          # Instalación ordenada de PostgreSQL
├── scripts/          # Herramientas de apoyo y datos de ejemplo
│   ├── __init__.py
│   └── datos_ejemplo.py
├── tests/            # Pruebas automatizadas
│   ├── __init__.py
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

El archivo `main.py` se limita a ejecutar la aplicación. La inicialización de los componentes se realiza desde `aplicacion/arranque.py`, manteniendo la separación de responsabilidades.

La carpeta `scripts/` contiene herramientas independientes de la ejecución principal.

La carpeta `tests/` contiene pruebas automatizadas que utilizan instalaciones temporales y aisladas, sin modificar la base habitual del usuario.

## Arquitectura y programación orientada a objetos

El sistema organiza sus responsabilidades mediante capas:

| Capa | Responsabilidad |
|---|---|
| Presentación | Interacción con el usuario, menús y formularios |
| Aplicación | Coordinación de operaciones y reglas de autorización |
| Dominio | Entidades, validaciones y reglas del negocio |
| Infraestructura | Persistencia, seguridad y comunicación externa |
| Base de datos | Almacenamiento, restricciones e integridad transaccional |

### Abstracción, herencia y polimorfismo

La clase abstracta `Persona`, ubicada en `dominio/persona.py`, define el contrato común mediante el método abstracto `tipo()`.

Las clases `Usuario` y `Cliente` heredan de `Persona` e implementan su propio comportamiento.

```mermaid
classDiagram
    class Persona {
        <<abstract>>
        +tipo() str
    }

    class Usuario {
        +tipo() str
        +puede_administrar_cuentas() bool
    }

    class Cliente {
        +tipo() str
        +normalizado() Cliente
    }

    Persona <|-- Usuario
    Persona <|-- Cliente
```

| Concepto | Aplicación |
|---|---|
| Abstracción | Persona establece un contrato común |
| Herencia | Usuario y Cliente heredan de Persona |
| Polimorfismo | Cada subclase proporciona su propia implementación de tipo() |
| Encapsulamiento | Los datos y operaciones se mantienen dentro de componentes con responsabilidades definidas |
| Separación de responsabilidades | Los servicios coordinan las operaciones y los repositorios gestionan la persistencia |

La implementación conserva los constructores, validaciones y permisos existentes de Usuario y Cliente.

El objeto Usuario representa una cuenta autenticada y no necesita incorporar directamente datos personales de contacto ni hashes de contraseñas.

La incorporación de Guia y la concordancia completa con el diagrama UML general se coordinarán con el responsable del catálogo y modelado.

## Seguridad del sistema

### Autenticación y autorización

- Contraseñas protegidas mediante bcrypt con sal aleatoria y factor de trabajo 12.
- Validación centralizada de contraseñas antes de generar el hash.
- Política actual: mínimo de ocho caracteres, una letra y un número; máximo de 72 bytes en UTF-8 por la limitación de bcrypt.
- Se recomienda utilizar contraseñas largas, únicas y difíciles de adivinar.
- Ingreso de contraseñas sin mostrar su contenido; en la consola compatible de Windows se utilizan asteriscos.
- Bloqueo temporal después de tres intentos fallidos, con duración de cinco minutos.
- Expiración de sesión por quince minutos de inactividad, comprobada al solicitar operaciones protegidas.
- Validación de roles y permisos desde los servicios.
- Mensajes genéricos ante errores de autenticación.
- Cuenta técnica remota independiente de las cuentas locales.
- Autorización del superadministrador para generar datos de ejemplo.

### Protección de datos

- Cifrado de datos personales recuperables mediante Fernet.
- Índices HMAC-SHA256 para búsquedas de información protegida.
- Claves independientes para cifrado e índices, generadas localmente.
- Consultas SQL parametrizadas y validación de entradas.
- Restricciones de integridad en SQLite y PostgreSQL.
- Transacciones y rollback ante fallos.
- Creación de tablas e índices mediante `IF NOT EXISTS` y control de versiones del esquema local.
- Esquema remoto `aventura` privado, con RLS y permisos restringidos.
- Operaciones remotas mediante funciones RPC autorizadas.
- No se requiere una clave administrativa de Supabase ni la contraseña de PostgreSQL para ejecutar la aplicación.
- Token de renovación almacenado cifrado localmente y token de acceso mantenido en memoria.
- Solicitudes pendientes de sincronización almacenadas de forma cifrada.
- Exclusión de configuraciones privadas y bases de datos locales mediante `.gitignore`.

### Validaciones de formularios

| Campo | Validación |
|---|---|
| Nombres y apellidos | Letras y separadores admitidos; rechazo de números y símbolos no permitidos |
| RUT de cliente | Guion obligatorio y dígito verificador mediante módulo 11 |
| Teléfono | Formato chileno, normalizado con prefijo +56 |
| Correo de cliente | Formato válido y dominio Gmail obligatorio |
| Correo de usuario | Formato de correo válido |
| Nombre de usuario | Entre 3 y 40 caracteres del conjunto permitido |
| Contraseña nueva | Política centralizada y comprobación de confirmación |
| Identificadores y cupos | Enteros positivos dentro del rango admitido |
| Pago | Medio permitido e importe exacto de la cotización |
| Observaciones | Máximo de 1000 caracteres y validación de caracteres |
| Movilización | Opción afirmativa, negativa o sin informar |

Los formularios de clientes, cuentas y reservas solicitan nuevamente los campos inválidos sin perder los datos correctos ya ingresados, según el flujo implementado.

El formulario de reserva permite ingresar `0` para cancelar y volver al menú antes de confirmar la operación.

La extensión de la cancelación a los demás formularios y el tratamiento individual de conflictos por datos duplicados siguen pendientes.

### Manejo de errores

- Excepciones específicas según el tipo de operación y excepciones personalizadas del dominio.
- Mensajes centralizados y comprensibles, sin mostrar consultas SQL, credenciales ni trazas técnicas al usuario en los casos controlados.
- Registro técnico local de fallos de almacenamiento, comunicación y sincronización.
- Liberación controlada de recursos.
- Rollback automático en transacciones fallidas.
- Los errores de infraestructura no se tratan como errores de formato de un campo.
- Las solicitudes pendientes conservan su referencia para permitir su seguimiento.

### Comunicación HTTP

- Autenticación mediante Bearer Token y Publishable Key.
- Timeout de conexión de cinco segundos; lectura y escritura de diez segundos.
- Hasta tres intentos para consultas con errores recuperables y espera progresiva.
- Manejo de códigos HTTP y errores de transporte.
- Renovación anticipada de tokens.
- Recuperación controlada ante HTTP 401.
- Ante un primer HTTP 401 durante la sincronización, se programa un intento de renovación para el siguiente ciclo.
- Si la renovación es rechazada o persiste la falta de autorización, se detienen los envíos y se requiere una nueva vinculación.
- No se repiten escrituras de forma indiscriminada.
- Las reservas pendientes conservan su código de operación para permitir reintentos idempotentes.
- Verificación de certificados y nombre del servidor mediante TLS.
- Nunca se debe desactivar la verificación de certificados.

### Rendimiento y sincronización

- La revisión local de cambios se programa aproximadamente cada 30 segundos.
- La huella SHA-256 del catálogo permite omitir envíos repetidos cuando los datos no cambian.
- Si no hay cambios ni incidencias, se conserva un envío periódico de comprobación cada cinco minutos.
- La huella se actualiza después de una respuesta satisfactoria de Supabase.
- La huella se mantiene únicamente en memoria; al reiniciar se vuelve a enviar el catálogo.
- Las solicitudes pendientes se procesan independientemente de que cambie el catálogo.
- Las transacciones SQLite no permanecen abiertas durante solicitudes HTTP.
- El sincronizador utiliza mecanismos de exclusión mutua para evitar ciclos superpuestos dentro de la misma instancia.
- La reducción de tráfico es una mejora esperada; todavía no se dispone de mediciones de rendimiento reproducibles.

### Integridad de reservas y pagos

El sistema realiza una primera comprobación de cupos y precios al generar una cotización.

Antes de confirmar una reserva, se comprueban nuevamente los datos para evitar utilizar información desactualizada.

En modo local, la reserva, el pago y su evento asociado se registran dentro de una misma transacción SQLite.

Se utiliza `BEGIN IMMEDIATE` para adquirir el bloqueo de escritura antes de comprobar definitivamente la disponibilidad.

Si ocurre un fallo durante el almacenamiento del pago, la transacción revierte también la reserva.

Cada solicitud posee un código único que permite identificar los reintentos de una misma operación.

La reutilización de un código con información diferente se rechaza.

En modo sincronizado, PostgreSQL realiza sus propias validaciones de disponibilidad, precio, autorización e importe antes de registrar la reserva y el pago.

## Cómo ejecutar

### 1. Requisitos previos

- Python 3.11 o posterior (Python 3.13 recomendado para reproducir el entorno utilizado en el desarrollo).
- SQLite 3.37 o posterior, disponible mediante el módulo `sqlite3` de Python.
- Git y Visual Studio Code (recomendado).
- Acceso a internet para descargar el proyecto, instalar dependencias y configurar Supabase.
- Una cuenta en [Supabase](https://supabase.com/) si se utilizará la sincronización remota.

Una vez instalado, el núcleo local puede funcionar sin internet.

Los comandos siguientes corresponden a Windows PowerShell.

### 2. Clonar el repositorio

```powershell
git clone https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello.git
cd Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello
```

Abrir esta carpeta en Visual Studio Code y ejecutar los comandos siguientes desde su terminal integrada o PowerShell.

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

Si PowerShell impide ejecutar el script de activación, no modificar las políticas de seguridad.

Los comandos de esta guía utilizan directamente el ejecutable del entorno virtual.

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

El sistema genera automáticamente:

- Las claves locales de cifrado e índices HMAC.
- El archivo privado `.env`.
- La carpeta `datos_locales/`.
- La base de datos SQLite.
- Las tablas e índices correspondientes.

El asistente solicita los datos de la primera cuenta:

1. Nombre de usuario.
2. Nombre completo.
3. Teléfono chileno.
4. Correo electrónico.
5. Contraseña y confirmación.

La cuenta inicial tiene el rol de superadministrador.

Cada instalación debe definir sus propias credenciales. No existen credenciales predeterminadas.

**Importante:** no copiar `.env.example` como un `.env` vacío antes de ejecutar este comando.

No ejecutar una reinstalación ni eliminar las claves de una instalación existente para solucionar un error.

Si solo se desea trabajar en modo local, se puede continuar directamente con el paso 11.

Para utilizar la sincronización remota, completar los pasos 7 a 10 antes de registrar ventas.

Una base con reservas locales previas necesita una migración antes de vincularse.

### 7. Crear un proyecto en Supabase

1. Acceder al [Dashboard de Supabase](https://supabase.com/dashboard) e iniciar sesión.
2. Seleccionar o crear una organización propia y elegir **New project**.
3. Asignar un nombre al proyecto, seleccionar la región y el plan adecuados, y definir una contraseña de base de datos segura y exclusiva.
4. Crear el proyecto y comprobar que esté disponible.
5. Mantener habilitada la Data API para utilizar las funciones RPC del esquema `public`.

La contraseña de PostgreSQL es de administración del proyecto y no debe introducirse en la aplicación Python.

No es necesario configurar una cadena de conexión directa, Session Pooler ni Transaction Pooler.

**Importante:** la arquitectura actual admite una instalación local autorizada por proyecto remoto.

Cada integrante debe crear su propio proyecto de pruebas y utilizar sus propias credenciales.

Los proyectos independientes no comparten datos ni cupos entre sí.

No vincular dos bases locales independientes al mismo proyecto.

### 8. Crear las tablas y funciones remotas

En el proyecto recién creado, acceder a **SQL Editor** o al editor de consultas equivalente del Dashboard.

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
3. En Supabase, crear una consulta nueva mediante **New query**.
4. Pegar el contenido y presionar **Run**.
5. Verificar que termine sin errores antes de pasar al siguiente archivo.

Guardar una consulta no equivale a ejecutarla.

Un resultado exitoso sin filas es normal para scripts que crean estructuras o funciones.

Si aparece un error, detener la instalación y revisar el archivo y el mensaje antes de continuar.

No modificar las políticas de acceso ni ejecutar comandos destructivos para omitir errores.

Para comprobar que se crearon las tablas, ejecutar una consulta nueva:

```sql
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'aventura'
  AND table_type = 'BASE TABLE'
ORDER BY table_name;
```

El esquema `aventura` debe aparecer en la base.

No agregarlo a la lista de esquemas expuestos por la Data API ni conceder acceso directo a `anon` o `authenticated`.

Las funciones autorizadas se encuentran en `public`.

### 9. Crear y autorizar la cuenta técnica de sincronización

Esta cuenta pertenece a Supabase Auth y es distinta del superadministrador y de los vendedores creados en la aplicación local.

1. En el mismo proyecto Supabase, acceder a **Authentication > Users**.
2. Seleccionar **Add user** y la opción de creación de usuario con correo y contraseña (**Create new user**, según la interfaz).
3. Definir un correo bajo control del responsable y una contraseña exclusiva.
4. Confirmar la cuenta mediante el mecanismo correspondiente. Si el panel ofrece **Auto Confirm User**, puede utilizarse para la cuenta técnica creada por el propietario.
5. Comprobar que el usuario pueda autenticarse mediante correo y contraseña.
6. Copiar el identificador UUID de esa cuenta desde su ficha en **Authentication > Users**.
7. Abrir `supabase/sql/06_autorizar_equipo.sql`.
8. Copiar la sentencia de autorización en una consulta nueva del SQL Editor del propio proyecto.
9. Quitar los comentarios de las tres líneas de la sentencia `INSERT` y reemplazar el marcador `UUID_DE_LA_CUENTA_DE_SINCRONIZACION` por el UUID de la cuenta técnica, únicamente en el editor privado de Supabase.
10. Presionar **Run** y verificar que no aparezcan errores.

No utilizar el identificador del proyecto, el correo ni el UUID de otra cuenta para realizar la autorización.

No modificar el archivo SQL 06 del repositorio con el UUID real.

El archivo publicado debe conservar exclusivamente el marcador de ejemplo.

No guardar ni compartir capturas con los datos de la cuenta.

Para comprobar la autorización sin mostrar identificadores privados:

```sql
SELECT EXISTS (
    SELECT 1
    FROM aventura.configuracion
    WHERE id = 1 AND propietario IS NOT NULL
) AS cuenta_autorizada;
```

El resultado esperado es `true`.

En una instalación nueva la sentencia autoriza la cuenta elegida.

En un proyecto previamente configurado, `ON CONFLICT DO NOTHING` conserva el registro existente y no sustituye al propietario.

Si ya existía una autorización, el responsable debe comprobarla de manera privada antes de vincular.

### 10. Obtener los datos de conexión y vincular el equipo

En Supabase, abrir **Connect** y localizar la URL del proyecto y su Publishable Key.

También se pueden consultar las claves desde **Settings > API Keys** y la URL en la configuración de la Data API, según la versión del Dashboard.

| Dato solicitado | Dónde obtenerlo |
|---|---|
| URL del proyecto | URL HTTPS del proyecto, sin agregar `/rest/v1`, `/auth/v1` ni otros sufijos |
| Publishable Key | Clave publicable del mismo proyecto, cuyo prefijo es `sb_publishable_` |
| Correo de sincronización | Cuenta técnica creada en Authentication > Users |
| Contraseña de sincronización | Contraseña definida para esa cuenta técnica |
| Usuario y contraseña locales | Superadministrador creado mediante `--configurar` |

El código espera una URL del dominio `supabase.co` y una Publishable Key moderna.

No utilizar la clave `anon` heredada, una Secret Key, `service_role`, un token personal ni la contraseña de PostgreSQL.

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

Si la URL o la clave publicable ya están configuradas, el asistente reutiliza sus valores.

La contraseña remota se introduce de forma protegida y no se guarda en texto plano en `.env`.

Cuando la vinculación se complete, deben aparecer mensajes equivalentes a:

```text
Equipo vinculado correctamente.
Configuración privada guardada.
Ya puedes iniciar la aplicación.
```

El asistente conserva las claves locales y guarda automáticamente la configuración de conexión en `.env`, habilita la sincronización y almacena cifrado el token de renovación en la base local.

No es necesario escribir las credenciales en archivos Python ni editar manualmente `.env` en una instalación nueva.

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

Para crear un vendedor, elegir **2. Crear usuario**, completar los campos solicitados y seleccionar el rol **1. Vendedor**.

Para crear un administrador, seleccionar **2. Administrador** en la selección de rol.

Cada cuenta debe tener credenciales propias.

El vendedor dispone de las siguientes funcionalidades:

| Opción | Funcionalidad |
|---|---|
| 1 | Registrar cliente |
| 2 | Buscar cliente por RUT |
| 3 | Confirmar reserva |
| 4 | Consultar estado de solicitudes en modo sincronizado |
| 0 | Cerrar sesión |

El administrador puede iniciar sesión; su menú de gestión de catálogo todavía está pendiente de integración.

### 12. Comprobar la sincronización

1. Iniciar sesión como vendedor en una instalación vinculada.
2. Seleccionar **4. Estado de solicitudes**.
3. Comprobar que, después de una comunicación satisfactoria, aparezca el mensaje `Último envío completado.`
4. Registrar un cliente con datos exclusivamente de prueba.
5. Mantener la aplicación abierta y verificar que la sincronización no informe errores.
6. Consultar los totales en el SQL Editor del proyecto propio para comprobar que se reciben los registros, sin exponer datos personales.

```sql
SELECT COUNT(*) AS total_usuarios
FROM aventura.usuario;

SELECT COUNT(*) AS total_clientes
FROM aventura.cliente;
```

Comparar los totales antes y después del registro de prueba.

En condiciones normales, los cambios se revisan aproximadamente cada 30 segundos; los fallos pueden ampliar el intervalo de reintento.

El estado de sincronización corresponde a la última comunicación realizada.

Si no hay cambios, una desconexión puede no detectarse hasta el próximo envío periódico.

Para probar reservas y pagos debe existir una salida publicada, con fecha futura, un paquete activo y cupos disponibles en la base local.

Estas salidas pueden generarse mediante el script de datos de ejemplo descrito más adelante.

La sincronización del catálogo parte de los datos locales.

No insertar salidas únicamente en Supabase esperando que aparezcan automáticamente en SQLite: el catálogo no implementa descarga bidireccional.

### 13. Consultar las opciones de ejecución

```powershell
.\.venv\Scripts\python.exe main.py --help
```

| Comando | Propósito |
|---|---|
| `main.py` | Iniciar la aplicación |
| `main.py --configurar` | Preparar una instalación nueva y crear el superadministrador |
| `main.py --vincular-supabase` | Vincular la instalación local con Supabase |
| `main.py --help` | Consultar las opciones disponibles |

Utilizar un argumento de configuración por vez.

Si el entorno virtual se activó previamente, se puede cerrar con:

```powershell
deactivate
```

## Generación de datos de ejemplo

La herramienta `scripts/datos_ejemplo.py` permite generar los registros necesarios para comprobar las funcionalidades de reservas y pagos sin depender de la implementación completa del catálogo.

Corresponde a la issue #27 del proyecto.

### Requisitos

- Tener el entorno virtual y las dependencias instaladas.
- Haber configurado SQLite mediante `main.py --configurar`.
- Disponer de una cuenta de superadministrador.
- Utilizar exclusivamente una instalación de desarrollo o pruebas.
- Mantener cerrada la aplicación principal durante la generación.

### Ejecución

Desde PowerShell:

```powershell
.\.venv\Scripts\python.exe -m scripts.datos_ejemplo
```

El asistente solicitará iniciar sesión con una cuenta de superadministrador de la instalación.

Posteriormente mostrará las siguientes opciones:

```text
1. Generar datos de ejemplo
0. Cancelar y salir
```

Seleccionar la opción `1` para generar los registros.

### Registros generados

| Registro | Cantidad |
|---|---:|
| Destinos ficticios | 2 |
| Paquetes | 1 |
| Guías con datos cifrados | 1 |
| Relaciones entre paquete y destinos | 2 |
| Salidas publicadas | 2 |

### Características de las salidas

| Característica | Salida de prueba A | Salida de prueba B |
|---|---:|---:|
| Capacidad inicial | 10 cupos | 1 cupo |
| Precio por persona | $20.000 CLP | $20.000 CLP |
| Estado | Publicada | Publicada |
| Fecha inicial | 30 días después de la generación | 37 días después de la generación |

Las fechas se calculan automáticamente durante la primera ejecución.

Los identificadores de salida se muestran al finalizar el script y dependen de los registros existentes.

### Cálculo del precio de ejemplo

Los datos respetan las reglas de negocio RN01 y RN02.

| Concepto | Importe |
|---|---:|
| Entrada del destino A | $5.000 CLP |
| Entrada del destino B | $7.000 CLP |
| Gastos variables por pasajero | $2.000 CLP |
| Gastos fijos distribuidos por pasajero | $1.000 CLP |
| Costo unitario total | $15.000 CLP |
| Margen sobre el precio de venta | 25 % |
| Precio final por persona | $20.000 CLP |

El precio se obtiene aplicando la siguiente fórmula:

```text
Precio de venta = Costo unitario / (1 - Margen)
Precio de venta = 15000 / (1 - 0.25)
Precio de venta = 20000 CLP
```

El cálculo corresponde a los valores de ejemplo definidos para las pruebas y no sustituye la implementación general del cálculo de precios del catálogo.

### Seguridad e integridad del script

- Requiere una cuenta de superadministrador.
- Reutiliza los repositorios existentes.
- Utiliza consultas SQL parametrizadas.
- Protege los datos de contacto del guía mediante cifrado.
- Genera los registros dentro de una misma transacción.
- Revierte las inserciones si ocurre un fallo durante la generación.
- Evita duplicaciones al volver a ejecutar el script sin modificar los datos generados.
- No elimina reservas ni pagos existentes.
- No restablece los cupos vendidos.
- No contiene credenciales reales.

Si el script se ejecuta nuevamente y los datos existentes coinciden con la configuración esperada, debe informar que no se generaron registros duplicados.

Si las salidas existentes ya vencieron o se agotaron, el script no las modifica automáticamente.

En una instalación vinculada a Supabase, los registros de ejemplo podrán sincronizarse con el proyecto remoto de pruebas.

### Comprobar una reserva con los datos generados

1. Iniciar la aplicación.
2. Crear una cuenta de vendedor mediante el superadministrador, si todavía no existe.
3. Iniciar sesión como vendedor.
4. Registrar un cliente con datos ficticios.
5. Seleccionar la opción de confirmar reserva.
6. Ingresar el identificador de una salida de ejemplo disponible.
7. Seleccionar la cantidad de cupos.
8. Elegir un medio de pago permitido.
9. Introducir el importe total correspondiente.
10. Confirmar la operación.

En modo local, la reserva puede confirmarse directamente en SQLite.

En modo sincronizado, se debe consultar el estado de la solicitud hasta recibir la confirmación remota.

Para comprobar el control del último cupo, realizar una reserva en la salida de capacidad uno.

Después de su confirmación, intentar registrar una segunda reserva en la misma salida.

El sistema debe rechazarla por falta de cupos.

El criterio de aceptación de realizar una reserva en menos de cinco minutos desde una copia nueva del repositorio debe comprobarse mediante una instalación independiente y registrar su tiempo de ejecución.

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

Las claves locales se generan con `--configurar`.

La configuración remota se guarda con `--vincular-supabase`.

Normalmente no es necesario proporcionar un certificado adicional. La aplicación verifica TLS utilizando las autoridades de confianza del contexto SSL configurado.

No publicar:

- Archivos `.env`.
- Contraseñas.
- Tokens.
- Claves reales.
- UUID de autorización.
- Referencias de proyectos personales.
- Certificados locales.
- Rutas privadas.
- Bases de datos.
- Registros técnicos con información privada.

Aunque la Publishable Key está diseñada para aplicaciones cliente, este proyecto mantiene su configuración fuera del código fuente.

Una Secret Key o `service_role` nunca debe utilizarse en la aplicación cliente.

Antes de realizar un commit, comprobar qué archivos se incluirán:

```powershell
git status --short
git diff --cached --name-only
git check-ignore .env .venv/ datos_locales/ logs/ certificados/
```

El `.gitignore` no protege archivos que ya hayan sido registrados en Git.

Si se publicó un secreto, informar al responsable y revocarlo o rotarlo según corresponda.

Eliminar el archivo en un commit posterior no borra automáticamente el historial.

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

La inicialización conserva los registros existentes y controla la versión del esquema.

La configuración de sincronización y las solicitudes pendientes se guardan en tablas de soporte locales.

### Integridad transaccional

Las operaciones de escritura utilizan transacciones SQLite.

La reserva, el pago y su evento correspondiente se registran conjuntamente en modo local.

Si una de las escrituras falla, se realiza rollback de la transacción.

La base aplica restricciones de claves primarias, claves foráneas, unicidad, obligatoriedad y validación de valores.

### Respaldo

Para respaldar una instalación, cerrar la aplicación y conservar de manera segura la base y sus claves originales.

No regenerar las claves para intentar recuperar registros previamente cifrados.

No copiar el respaldo al repositorio ni compartirlo con otros integrantes.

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
| HTTP 401 | Se programa una recuperación controlada de la sesión |
| Renovación rechazada | Se detienen los envíos y se requiere una nueva vinculación |

### Estados de una solicitud

| Estado | Descripción |
|---|---|
| `pendiente` | La solicitud se encuentra guardada localmente y espera confirmación |
| `confirmada` | La reserva y su pago asociado fueron registrados |
| `requiere_revision` | La operación no pudo confirmarse y necesita revisión |

En modo vinculado, una solicitud pendiente no significa que exista una reserva confirmada ni un pago registrado.

No cobrar nuevamente ni crear otra solicitud para sustituir una operación cuyo resultado aún se desconoce.

Revisar primero su estado y referencia.

El formulario informa que la solicitud se procesará cuando el servicio de sincronización esté disponible y recomienda mantener la aplicación abierta.

En modo exclusivamente local, el servicio de reservas utiliza la transacción SQLite.

Este modo no equivale a una venta confirmada por Supabase y no debe mezclarse con el modo remoto sin una migración adecuada.

### Comprobar una reserva sin conexión

1. Iniciar la aplicación en una instalación vinculada.
2. Iniciar sesión como vendedor.
3. Comprobar que exista una salida disponible.
4. Desconectar la conexión a internet.
5. Registrar una solicitud de reserva con datos ficticios.
6. Consultar el estado de solicitudes y comprobar que permanezca pendiente.
7. Restablecer la conexión sin cerrar la aplicación.
8. Consultar nuevamente el estado después de que el sincronizador procese la operación.
9. Verificar que se confirme la reserva y se registre el pago, siempre que se cumplan las condiciones de disponibilidad.

Esta prueba se realizó durante el desarrollo y se comprobó la persistencia de la reserva y su pago en Supabase.

El criterio original de confirmación local de H14 debe actualizarse o acordarse con el docente para reflejar el funcionamiento actual, que utiliza confirmación remota.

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
| No existen salidas para probar | Ejecutar el script `scripts.datos_ejemplo` |
| Cupos insuficientes | Seleccionar otra salida o reducir la cantidad solicitada |
| Pago incorrecto | Ingresar el importe exacto de la cotización |
| Datos duplicados | Consultar el registro existente y corregir los datos; la base mantiene sus restricciones de unicidad |
| No se encuentra la carpeta tests | Comprobar que exista en la raíz del proyecto y contenga sus archivos correspondientes |
| Error al importar scripts o tests | Ejecutar los módulos desde la raíz del proyecto utilizando `python -m` |

Los detalles técnicos se registran localmente cuando corresponde.

Revisarlos de forma privada y compartir únicamente mensajes anonimizados si se solicita ayuda.

## Pruebas del sistema

Las pruebas se organizan de acuerdo con los criterios de aceptación del backlog y los requerimientos no funcionales.

### Estrategia de pruebas

- Pruebas manuales mediante los formularios de la aplicación.
- Pruebas automatizadas mediante unittest.
- Pruebas de integración sobre SQLite.
- Verificación de registros persistentes mediante consultas SQL.
- Pruebas de concurrencia mediante tareas ejecutadas en paralelo.
- Inyección controlada de fallos para comprobar rollback.
- Pruebas de idempotencia mediante reintentos de una misma operación.
- Respuestas HTTP controladas mediante httpx.MockTransport.
- Pruebas de funcionamiento online y offline contra Supabase.
- Pruebas de abstracción, herencia y polimorfismo.

Las pruebas automatizadas crean sus propias bases temporales, cuentas ficticias, contraseñas aleatorias y claves criptográficas independientes.

No requieren utilizar las credenciales de la instalación habitual.

### Archivos de pruebas

| Archivo | Propósito |
|---|---|
| [test_concurrencia.py](tests/test_concurrencia.py) | Comprobar que dos vendedores no puedan confirmar simultáneamente el último cupo |
| [test_rollback.py](tests/test_rollback.py) | Comprobar atomicidad y recuperación cuando falla el almacenamiento del pago |
| [test_idempotencia.py](tests/test_idempotencia.py) | Comprobar reintentos, conflictos de códigos y rechazo de importes incorrectos |
| [test_http_401.py](tests/test_http_401.py) | Comprobar recuperación de sesión, HTTP 401 persistente y renovación rechazada |
| [test_persona.py](tests/test_persona.py) | Comprobar abstracción, herencia, polimorfismo y conservación de comportamientos existentes |

### Comprobar la sintaxis

```powershell
.\.venv\Scripts\python.exe -m compileall -q main.py aplicacion dominio infraestructura presentacion sqlite scripts tests
```

Esta comprobación permite detectar errores de sintaxis, pero no sustituye las pruebas de ejecución.

### Ejecutar todas las pruebas automatizadas

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

### Ejecutar pruebas individuales

**Concurrencia:**

```powershell
.\.venv\Scripts\python.exe -m unittest tests.test_concurrencia -v
```

**Rollback:**

```powershell
.\.venv\Scripts\python.exe -m unittest tests.test_rollback -v
```

**Idempotencia y validación de pagos:**

```powershell
.\.venv\Scripts\python.exe -m unittest tests.test_idempotencia -v
```

**Recuperación ante HTTP 401:**

```powershell
.\.venv\Scripts\python.exe -m unittest tests.test_http_401 -v
```

**Abstracción, herencia y polimorfismo:**

```powershell
.\.venv\Scripts\python.exe -m unittest tests.test_persona -v
```

### Pruebas disponibles

| Área | Cantidad de pruebas |
|---|---:|
| Concurrencia | 1 |
| Rollback y recuperación | 1 |
| Idempotencia | 1 |
| Validación de importes | 1 |
| Recuperación HTTP 401 | 3 |
| Abstracción | 1 |
| Herencia y polimorfismo | 1 |
| Total | 9 |

El conjunto actualizado contiene nueve métodos de prueba.

La aprobación completa debe comprobarse ejecutando la suite en la versión integrada del proyecto.

### Prueba de concurrencia

Dos vendedores cotizan una salida con un solo cupo disponible.

Las tareas se coordinan mediante una barrera para que ambas hayan realizado la cotización antes de intentar confirmar.

Posteriormente, cada vendedor utiliza el servicio real de reservas mediante conexiones SQLite independientes.

Resultados comprobados durante el desarrollo:

| Comprobación | Resultado |
|---|---:|
| Solicitudes concurrentes | 2 |
| Reservas confirmadas | 1 |
| Solicitudes rechazadas por falta de cupos | 1 |
| Pagos registrados | 1 |
| Cupos vendidos | 1 |
| Eventos registrados | 1 |
| Errores de claves foráneas | 0 |
| Integridad de SQLite | Correcta |

La prueba comprueba el control transaccional local y no representa una certificación de concurrencia entre instalaciones independientes conectadas a Supabase.

### Prueba de rollback

Se provoca un fallo controlado durante la inserción del pago mediante un trigger creado exclusivamente en una base temporal.

El servicio real de reservas debe revertir toda la transacción.

Resultados comprobados durante el desarrollo:

| Comprobación | Resultado |
|---|---:|
| Reservas incompletas | 0 |
| Pagos incompletos | 0 |
| Eventos inconsistentes | 0 |
| Cupos disponibles conservados | 1 |
| Errores de claves foráneas | 0 |
| Integridad de SQLite | Correcta |
| Recuperación después de retirar el fallo | Correcta |

El trigger utilizado pertenece únicamente al entorno temporal de pruebas y no modifica la base habitual.

La prueba verifica la atomicidad ante el fallo provocado, no todos los escenarios posibles de pérdida de almacenamiento o interrupción del sistema.

### Prueba de idempotencia

Se ejecuta cinco veces el método real de confirmación utilizando la misma solicitud y el mismo código de operación.

También se intenta reutilizar el código con datos diferentes y generar una nueva solicitud cuando ya no quedan cupos.

Resultados comprobados durante el desarrollo:

| Comprobación | Resultado |
|---|---:|
| Ejecuciones de la misma solicitud | 5 |
| Reservas registradas | 1 |
| Pagos registrados | 1 |
| Cupos vendidos | 1 |
| Eventos registrados | 1 |
| Reutilización del código con datos diferentes | Rechazada |
| Nueva reserva sin cupos disponibles | Rechazada |
| Errores de claves foráneas | 0 |
| Integridad de SQLite | Correcta |

La prueba demuestra la idempotencia del servicio local en los casos comprobados.

La idempotencia de PostgreSQL mediante reintentos directos y la recuperación frente a respuestas HTTP de resultado incierto requieren pruebas adicionales.

### Prueba de validación de pagos

La prueba automatizada verifica que el servicio de reservas rechace importes inferiores o superiores al total de la cotización.

Después de cada rechazo se comprueba que no existan nuevas reservas, pagos ni eventos y que los cupos disponibles se mantengan.

La ejecución de esta prueba en el conjunto actualizado está pendiente de verificación.

### Pruebas de recuperación HTTP 401

Se utilizan respuestas HTTP controladas mediante `httpx.MockTransport`.

La lógica de comunicación, renovación, cifrado y persistencia pertenece al código real del proyecto.

| Escenario | Comportamiento esperado |
|---|---|
| Primer HTTP 401 | Programar renovación de sesión |
| Reintento inmediato | Evitar solicitudes antes del intervalo establecido |
| Renovación exitosa | Reintentar la sincronización utilizando el token renovado |
| Segundo HTTP 401 | Detener los envíos y requerir vinculación |
| Renovación rechazada | Detener los envíos posteriores |
| Rotación del refresh token | Almacenar el nuevo token cifrado |

Estas pruebas fueron ejecutadas durante el desarrollo.

La confirmación del resultado completo de la suite se realizará en la versión integrada.

Las respuestas controladas permiten reproducir errores sin revocar credenciales reales ni alterar la configuración del proyecto remoto.

Estas pruebas no sustituyen una prueba de recuperación ante HTTP 401 real de Supabase.

### Pruebas de programación orientada a objetos

| Comprobación | Resultado esperado |
|---|---|
| Instanciar Persona directamente | Generación de TypeError |
| Herencia de Usuario | Instancia reconocida como Persona |
| Herencia de Cliente | Instancia reconocida como Persona |
| Polimorfismo | Cada subclase devuelve su propio tipo |
| Permisos de usuario | Se conserva el comportamiento existente |
| Normalización de cliente | Se conservan las validaciones existentes |

Estas pruebas forman parte de la issue #28.

Su ejecución y las pruebas de regresión de inicio de sesión y registro de clientes deben comprobarse antes de dar por finalizada la integración.

### Pruebas de sincronización real

Durante el desarrollo se realizaron pruebas mediante la aplicación y consultas directas a PostgreSQL.

| Comprobación | Estado |
|---|---|
| Vinculación segura del equipo | Comprobada |
| Sincronización de usuarios | Comprobada |
| Sincronización de clientes | Comprobada |
| Sincronización del catálogo de ejemplo | Comprobada |
| Confirmación online de reservas | Comprobada |
| Registro del pago asociado | Comprobado |
| Cálculo de disponibilidad | Comprobado |
| Rechazo de una segunda reserva del último cupo | Comprobado |
| Solicitud registrada sin conexión | Comprobada |
| Confirmación al recuperar internet | Comprobada |
| Idempotencia remota mediante reintentos de la misma operación | Pendiente |
| Concurrencia remota | Pendiente |
| Recuperación HTTP 401 contra el servicio real | Pendiente |

Para consultar los registros remotos sin mostrar información personal, utilizar consultas de solo lectura.

```sql
SELECT
    COUNT(*) AS total_reservas
FROM aventura.reserva;
```

```sql
SELECT
    COUNT(*) AS total_pagos,
    COALESCE(SUM(monto_clp), 0) AS total_clp
FROM aventura.pago;
```

### Estado general de las comprobaciones

| Área | Estado |
|---|---|
| SQLite | Pruebas de rollback, concurrencia, integridad y restricciones realizadas |
| Clientes | Registro, consulta, validaciones y sincronización comprobados |
| Usuarios | Gestión de cuentas disponible; revisión de regresión pendiente |
| Autenticación | Inicio de sesión comprobado; pruebas sistemáticas de bloqueo y expiración pendientes |
| Seguridad | Hash, cifrado e índices HMAC implementados; revisión integral pendiente |
| HTTP | Manejo de errores y recuperación controlada implementados |
| TLS | Verificación de certificados implementada; pruebas exhaustivas pendientes |
| Reservas | Concurrencia, rollback, idempotencia local y confirmación remota comprobados |
| Datos de ejemplo | Generación y ejecución repetida comprobadas |
| Arquitectura | Separación de responsabilidades e incorporación de abstracción, herencia y polimorfismo |
| Rendimiento | Optimización de sincronización implementada; medición reproducible pendiente |

Los resultados de las pruebas deben actualizarse cuando se ejecute el conjunto completo sobre la versión final integrada.

Utilizar proyectos y datos ficticios de prueba, nunca información personal real.

Las evidencias de aceptación se consolidarán durante H15.

## Buenas prácticas de desarrollo

- Mantener la separación de responsabilidades entre las capas del sistema.
- Aplicar principios de programación orientada a objetos de acuerdo con las necesidades reales del proyecto.
- Reutilizar validaciones de dominio.
- Validar nuevamente en los servicios antes de persistir.
- Utilizar consultas SQL parametrizadas.
- Aplicar transacciones y restricciones de integridad.
- Evitar duplicaciones innecesarias de código.
- Mantener funciones y clases con responsabilidades definidas.
- Capturar excepciones específicas y evitar bloques vacíos que oculten errores.
- No desactivar la verificación de certificados TLS.
- Configurar timeout y reintentos controlados en las solicitudes HTTP.
- Optimizar mediante mediciones, evitando envíos innecesarios sin comprometer la consistencia.
- Mantener pruebas automatizadas independientes de la instalación habitual.
- Utilizar dependencias legítimas y revisar su compatibilidad y vulnerabilidades.
- Mantener secretos, registros privados y bases de datos fuera del repositorio.
- No utilizar datos personales reales para realizar pruebas.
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

La generación asistida de código no sustituye la revisión técnica, las pruebas de ejecución ni la comprensión de su funcionamiento por parte del equipo.

Los resultados de las pruebas deben provenir de la ejecución real del software y no de respuestas predefinidas.

## Contexto académico

Proyecto desarrollado para la Evaluación Sumativa 4 de la asignatura Programación Orientada a Objeto Seguro, correspondiente a la carrera de Ingeniería en Informática de INACAP.

Referencias oficiales:

- [Python · Documentación](https://docs.python.org/3/)
- [Python · unittest](https://docs.python.org/3/library/unittest.html)
- [Python · Abstract Base Classes](https://docs.python.org/3/library/abc.html)
- [Python · SQLite](https://docs.python.org/3/library/sqlite3.html)
- [SQLite · Transactions](https://www.sqlite.org/lang_transaction.html)
- [HTTPX · Documentación](https://www.python-httpx.org/)
- [Supabase · API Keys](https://supabase.com/docs/guides/getting-started/api-keys)
- [Supabase · Authentication Users](https://supabase.com/docs/guides/auth/users)
- [Supabase · Database Functions](https://supabase.com/docs/guides/database/functions)
- [Supabase · Data API](https://supabase.com/docs/guides/api/creating-routes)
