# Viajes Aventura · Sistema de gestión de paquetes turísticos

**TI3021 · Programación Orientada a Objeto Seguro · Evaluación Sumativa 4 · INACAP**

**Servicio Aventura** es la aplicación de escritorio en Python de la agencia **Viajes Aventura**. Al iniciar, intenta abrir la ventana gráfica. La consola (`--consola`) ofrece una alternativa para operar con los mismos servicios.

Cada paquete combina uno o más destinos y se programa en salidas con fecha, punto de encuentro, guía, precio y cupos disponibles.

Los vendedores atienden a los clientes y registran sus reservas. El cliente no necesita una cuenta en el sistema. El administrador gestiona el catálogo y el superadministrador administra las cuentas de acceso.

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
| Requerimientos funcionales | [RF01–RF31](docs/requerimientos/01_requerimientos_funcionales.md) |
| Requerimientos no funcionales y reglas de negocio | [RNF y RN](docs/requerimientos/02_requerimientos_no_funcionales.md) |
| Diagramas UML, BPMN y modelo relacional | [Diagramas](docs/diagramas/README.md) |
| Roles y responsabilidades | [Roles](docs/planificacion/roles.md) |
| Product Backlog y plan de sprints | [Backlog](docs/planificacion/backlog_y_sprints.md) |
| Carta Gantt | [Carta Gantt](docs/planificacion/carta_gantt.md) |
| Reuniones de seguimiento | [Registro de reuniones](docs/planificacion/registro_reuniones.md) |
| Informe técnico grupal | [Informe y anexos](Informe/README.md) · [Word](Informe/Informe_Tecnico_Grupal_Viajes_Aventura.docx) · [PDF](Informe/Informe_Tecnico_Grupal_Viajes_Aventura.pdf) |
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

Describe la versión de `main` del 17/12/2026, cuya suite completa de 120 pruebas se aprobó en [`4ed21bb`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/4ed21bb). La integración de servicios se registró en [`ad9df6f`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/ad9df6f), la ventana en [`73778af`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/73778af) y el cambio de arranque en [`4b05fd2`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/4b05fd2). La [ejecución de 82 pruebas con Tk](#evidencia-del-16122026) corresponde a `73778af`. Las ejecuciones del 17/12 (100 pruebas en `185a648`, 114 en `de3b8c6`, 119 en `98903f6` y 120 en `4ed21bb`) son posteriores al cambio de arranque.

El vendedor puede filtrar salidas por fecha y cupos desde la ventana o con la opción 8 de la consola. Las consultas distinguen las tarifas vigentes de los importes fijados al publicar. Las cuatro pruebas anteriores de consola y precios figuran en la [tabla de aceptación](#aceptación-por-criterio) con la referencia `df4f28f`.

«Implementada» indica que existe código y una vía para usar la función. La validación del equipo y el cierre de cada issue se registran por separado. En modo local, SQLite confirma la venta. En modo vinculado, la solicitud queda pendiente hasta que Supabase responda.

La barra superior de la ventana muestra el estado de la conexión: «Modo local» en una instalación sin Supabase; en modo vinculado, si Supabase responde, si hay una sincronización en curso o pendiente, o si no hay conexión. Al pasar el cursor muestra la hora del último envío confirmado y las reservas pendientes. Solo lee el estado del sincronizador en memoria y no abre conexiones (`presentacion/indicador_conexion.py`, 14 pruebas).

| Historia | Estado | Alcance |
|---|---|---|
| H01 | Implementada | SQLite con claves foráneas y transacciones locales. |
| H02 | Implementada | Gestión de cuentas con permisos del superadministrador. |
| H03 | Implementada | Inicio, bloqueo, caducidad y cierre de sesión. |
| H04 | Implementada | Alta, consulta, modificación, retiro y eliminación protegida de destinos. |
| H05 | Implementada | Alta y listado de guías con contacto cifrado. Control de agenda al publicar. |
| H06 | Implementada | Administración de paquetes y programación de salidas en el menú de consola. |
| H07 | Implementada | Cálculo en CLP con margen sobre el precio final. |
| H08 | Implementada | El vendedor consulta fechas, destinos, cupos y precio antes de elegir una salida. |
| H09 | Implementada | Cliente, reserva y pago completo en SQLite local. |
| H10 | Implementada | Consulta por código o RUT con filtros. |
| H11 | Implementada en modo local | Correcciones de observaciones y cancelaciones con devolución interna. La gestión remota queda fuera de esta versión. |
| H12 | Implementada | Reporte con datos de SQLite por fecha de inicio de salida. «Mis ventas» y «Actividad de vendedores» usan la fecha de compra. |
| H13 | Implementada · validada en escritorio el 17/12 | La ventana permite gestionar cuentas, destinos, guías, paquetes y salidas según el rol. El vendedor registra clientes, filtra salidas, confirma ventas y consulta el historial. En modo local puede corregir observaciones y cancelar cupos. Administración resuelve las solicitudes pendientes (todas las cancelaciones totales y las parciales pedidas con menos de 48 horas de anticipación) y consulta los reportes y la actividad de los vendedores. El vendedor además actualiza el contacto de sus clientes, guarda comprobantes en TXT y consulta sus ventas. Cada usuario cambia su contraseña en «Mi perfil». En modo vinculado el vendedor consulta sus solicitudes. Solo la respuesta de Supabase confirma la venta. |
| H14 | Implementada en modo vinculado | Cola cifrada, reintentos y resultado por referencia. Ver [evidencias de reconexión y reintento](docs/evidencias/README.md). |
| H15 | Parcial | Se comprobó la instalación desde un clon limpio y se cronometró la primera reserva (#27): 11 min 30 s, sobre la meta de cinco minutos. Quedan la revisión final y el ensayo de #29. |
| H16 | Implementada | Cambiar fechas conserva el recorrido. Administración y ventas pueden filtrar por fecha y cupos. |
| H17 | Implementada | Ficha e historial del cliente y actualización de su teléfono y correo. El RUT no se edita. |
| H18 | Implementada | «Mis ventas» del vendedor y actividad de cada vendedor para administración, por fecha de compra. |
| H19 | Implementada | Comprobante interno de una reserva confirmada, visible y guardado en TXT, sin RUT, teléfono, correo ni costos internos. |
| H20 | Implementada | «Mi perfil»: cada usuario ve sus datos y cambia su contraseña. |

La aplicación registra el importe y el medio de pago. No efectúa transacciones bancarias. La comprobación del arranque desde un clon limpio (#24) y la medición hasta la primera reserva (#27) son verificaciones diferentes.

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
| CustomTkinter | Interfaz gráfica predeterminada de H13. La consola sigue disponible con `--consola`. |

## Estructura del proyecto

```text
./
│
├── aplicacion/       # Arranque y servicios de aplicación
├── dominio/          # Entidades, validaciones y excepciones
│   ├── persona.py    # Contrato abstracto
│   ├── usuario.py    # Cuenta y roles
│   ├── cliente.py    # Ficha de cliente
│   └── guia.py       # Contacto y disponibilidad (entre otros módulos)
├── infraestructura/ # Repositorios, seguridad y conexión externa
├── presentacion/     # Ventana gráfica, consola y formularios
├── sqlite/           # Esquema, conexión y cola local
├── supabase/         # Scripts SQL de la base remota
│   └── sql/          # Instalación ordenada de PostgreSQL
├── scripts/          # Herramientas de apoyo
│   └── datos_ejemplo.py
├── tests/            # Pruebas automatizadas
│   ├── base_agencia.py
│   └── test_*.py      # Índice completo en Pruebas del sistema
├── docs/             # Requerimientos, diagramas y planificación
├── bitacora-ia/      # Registros individuales y consolidado de IA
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

El menú de administración y los ejemplos utilizan `ServicioCatalogo.registrar_guia()`. El servicio cifra nombre, teléfono y correo. `_exigir_guia_libre()` comprueba la agenda dentro de la transacción de publicación. La función `etiqueta_persona()` de presentación usa `tipo()` para mostrar la etiqueta de una cuenta, un cliente o un guía.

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
- Contacto del guía cifrado en el servicio común al menú y al script de ejemplo.

### Validaciones de formularios

| Campo | Validación |
|---|---|
| Nombres y apellidos | Letras y separadores admitidos; rechazo de números y símbolos no permitidos |
| RUT de cliente | Guion obligatorio y dígito verificador mediante módulo 11 |
| Teléfono | Formato chileno, normalizado con prefijo +56 |
| Correo de cliente | Nombre, dominio y extensión válidos. El proveedor es libre |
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
- Tkinter, necesario para la ventana gráfica. En Windows viene con el instalador de Python; en Linux se instala con el paquete del sistema (`tk` en Arch o CachyOS, `python3-tk` en Debian o Ubuntu). La consola no lo necesita.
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

Una vez configurada la cuenta inicial, `main.py` intenta abrir la ventana. Si faltan los componentes gráficos o el equipo no dispone de pantalla, el programa avisa y continúa en consola. El argumento `--ventana` exige la interfaz gráfica y muestra un aviso si no puede abrirla.

La ventana permite gestionar cuentas, destinos, guías, paquetes y salidas según el rol. El vendedor registra clientes, filtra salidas, confirma ventas y consulta el historial. En modo local puede corregir observaciones y cancelar cupos. Administración resuelve las solicitudes pendientes (todas las cancelaciones totales y las parciales pedidas con menos de 48 horas de anticipación) y consulta los reportes y la actividad de los vendedores. El vendedor además actualiza el contacto de sus clientes, guarda comprobantes en TXT y consulta sus ventas. Cada usuario cambia su contraseña en «Mi perfil». En modo vinculado el vendedor consulta sus solicitudes. Solo la respuesta de Supabase confirma la venta.

Para seguir las instrucciones numeradas de consola, iniciar desde la raíz del proyecto. En la ventana, el vendedor trabaja en **Salidas disponibles** y **Buscar reserva**. Administración utiliza **Destinos**, **Guías**, **Paquetes** y **Salidas**. Al retirar un destino se conservan las ventas anteriores y se bloquean nuevas ventas de los recorridos afectados.

```powershell
.\.venv\Scripts\python.exe main.py --consola
```

Seleccionar **1. Iniciar sesión**. En la consola del superadministrador aparecen las siguientes opciones de cuentas.

1. Listar usuarios.
2. Crear usuario.
3. Modificar usuario.
4. Desactivar usuario.

Las opciones 5 a 9 corresponden al catálogo, la atención y los reportes según el modo de instalación. Para cerrar sesión usa `0`.

Para crear un vendedor, elegir **2. Crear usuario**, completar los campos solicitados y seleccionar el rol **1. Vendedor**. Para crear un administrador, seleccionar **2. Administrador** en la selección de rol. Cada cuenta debe tener credenciales propias.

El vendedor gestiona clientes y reservas. En modo vinculado consulta el estado en la opción 4. Administrador y superadministrador gestionan destinos y guías. Para registrar o listar un guía, elegir la opción 2 como administrador o la 6 como superadministrador. Para paquetes y salidas usar 3 o 7, respectivamente. El vendedor lista la oferta con 5, consulta el historial con 6 y filtra las salidas con 8. En modo local el vendedor también puede modificar o cancelar, y la administración resolver solicitudes y consultar reportes.

### 12. Comprobar la sincronización

1. En una instalación vinculada, ejecutar `python main.py --consola` con el entorno virtual activo e iniciar sesión como vendedor.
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
| `main.py` | Intentar abrir la ventana y usar la consola si el entorno gráfico no está disponible |
| `main.py --consola` | Iniciar directamente los menús de consola, incluido el flujo de venta |
| `main.py --ventana` | Exigir la ventana gráfica y avisar si no puede abrirse |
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

La tarifa actual de un destino puede cambiar después de publicar la salida. La consulta distingue las tarifas actuales del total de entradas fijado al publicar. La cotización conserva el precio de esa salida. Al reutilizar el recorrido se calculan los importes con las tarifas vigentes.

El script delega en `ServicioCatalogo.registrar_guia()`, que utiliza `Guia.normalizado()`, cifra nombre, teléfono y correo y serializa los días habilitados como JSON mediante `json.dumps()`. Reutiliza los repositorios, consultas parametrizadas y una transacción. Una segunda ejecución sobre los datos de ejemplo esperados no genera duplicados. No restablece cupos vendidos ni modifica automáticamente salidas vencidas o agotadas. La idempotencia comprueba el paquete marcado y sus capacidades; no es una auditoría exhaustiva de registros modificados manualmente.

### Probar una reserva

1. Ejecutar `.\.venv\Scripts\python.exe main.py --consola`. Si todavía no existe un vendedor, crearlo con la cuenta de superadministrador y cerrar la sesión.
2. Iniciar sesión como vendedor y seleccionar **1. Registrar cliente**. Usar exclusivamente datos ficticios válidos.
3. Seleccionar **3. Confirmar reserva** y elegir la salida de un cupo de la lista. Solicitar un cupo.
4. Registrar el importe exacto y un medio permitido, y confirmar.
5. En modo vinculado, consultar la opción 4 hasta que el resultado sea confirmado o requiera revisión.
6. Tras la primera confirmación, volver a consultar la oferta. La salida agotada debe desaparecer. El rechazo de una segunda confirmación sobre el mismo cupo se comprueba también en las pruebas automatizadas.

**Medición de la [#27](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/27).** Diego o Francisco debe empezar con un clon nuevo en otra carpeta y cronometrar desde el inicio del clonado hasta recibir el primer código de reserva. Utilizar el modo local, completar los pasos 1 a 6 de instalación, generar los datos de ejemplo y seguir el flujo de consola anterior. La meta es menos de cinco minutos. Anotar en la issue quién hizo la prueba, fecha, equipo, commit, tiempo real, resultado del último cupo y dificultades. El registro de instalación del 16/12 cubre el acceso a la aplicación. El resultado de la primera medición está en la [evidencia del 18/12/2026](#evidencia-del-18122026).

### Filtrar salidas y comprobar el precio

1. Como vendedor, elige **8. Filtrar salidas por fecha y cupos**. Ingresa la fecha inicial, la fecha final en formato AAAA-MM-DD y la cantidad mínima de cupos. Los extremos del período se incluyen.
2. Con los datos de ejemplo recién generados, usa el intervalo que abarca ambas salidas y pide dos cupos. Solo debe aparecer la de diez. Al pedir uno deben aparecer ambas.
3. Consulta la misma salida después de que administración cambie una tarifa de entrada en una base de pruebas. La tarifa de referencia se actualiza y el total de entradas al publicar y el precio por persona se conservan.
4. Reutiliza el recorrido en fechas compatibles con el guía. La nueva salida debe usar los precios vigentes y la anterior debe conservar su importe.
5. Para vender, elige la opción 3 e indica el ID de la salida. El filtro es una consulta. La venta vuelve a verificar la disponibilidad y el total.

### Atención de clientes y reportes en consola

| Rol | Menú |
|---|---|
| Vendedor | 3 muestra las salidas antes de reservar. 4 consulta solicitudes vinculadas. 5 lista salidas. 6 busca por código o RUT y filtra por vendedor o paquete. 7 permite corregir observaciones o cancelar cupos en modo local. 8 filtra salidas por fechas y cupos. |
| Administrador | 1 destinos, 2 guías, 3 paquetes y salidas, 4 gestionar solicitudes de cancelación en local, 5 reporte. |
| Superadministrador | 1 a 4 cuentas. 5 destinos, 6 guías, 7 paquetes y salidas, 8 gestionar solicitudes de cancelación en local, 9 reporte. |

En modo local se aceptan solicitudes de cambio antes del inicio de la salida. El vendedor indica cantidad y motivo. La cancelación parcial libera los cupos y registra el reembolso al medio original en la misma transacción, salvo que falten menos de 48 horas para el inicio: en ese caso queda pendiente de aprobación administrativa. Como la salida guarda solo la fecha de inicio, el sistema cuenta las 48 horas como dos días antes de esa fecha. Si se solicitan todos los cupos activos se conserva el saldo hasta la decisión administrativa. Una solicitud pendiente impide tramitar otra sobre la misma reserva. Si la salida ya comenzó, administración solo puede rechazar la solicitud. Las correcciones conservan el vendedor original y registran quién las efectuó.

El reporte incluye las salidas cuya fecha de inicio está dentro del período consultado, incluidos ambos extremos. El reporte usa la información confirmada que existe en SQLite. Los ingresos netos son los pagos menos las devoluciones. El resultado estimado resta los gastos fijos y, por cada cupo activo, las entradas y el gasto variable. Se trata de una estimación del viaje que supone que estos costos variables se evitan al cancelar. No equivale a un cierre contable.

En una instalación vinculada las correcciones y cancelaciones permanecen deshabilitadas para evitar cambios locales que Supabase desconozca. Las devoluciones se registran en CLP sin transferir dinero.

## Configuración privada

El archivo `.env.example` documenta los nombres de variables utilizados por el proyecto sin contener valores privados.

| Variable | Propósito |
|---|---|
| `AVENTURA_CLAVE_CIFRADO` | Clave local de cifrado Fernet |
| `AVENTURA_CLAVE_INDICE` | Clave independiente para índices HMAC |
| `AVENTURA_SINCRONIZAR` | Activa el modo sincronizado. Cambiar a 0 no borra una vinculación ya guardada |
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
| Registro y consulta de clientes | SQLite local. Solo se envían cambios en instalaciones vinculadas |
| Cotización de reserva | Utiliza el catálogo y los cupos conocidos localmente |
| Reserva en modo local | Confirma pago completo y reserva en la misma transacción SQLite |
| Reserva en modo vinculado | Guarda una solicitud cifrada en espera de respuesta |
| Confirmación remota | Supabase vuelve a validar disponibilidad, precio y permisos; registra reserva y pago de forma transaccional si procede |
| Reintento de una solicitud | Conserva el código de operación para evitar duplicar el mismo pago o reserva |
| Recuperación de conexión | El hilo de sincronización procesa las operaciones pendientes mientras la aplicación está abierta |
| Conflicto remoto | La solicitud puede quedar en estado `requiere_revision` |

En modo vinculado, una solicitud pendiente indica que el equipo todavía desconoce el resultado definitivo. No cobrar nuevamente ni crear otra solicitud para sustituir una operación cuyo resultado aún se desconoce. Revisar primero su estado y referencia.

En modo exclusivamente local, el servicio de reservas utiliza la transacción SQLite. Este modo no equivale a una venta confirmada por Supabase y no debe mezclarse con el modo remoto sin una migración adecuada.

### Estados y prueba offline

| Estado | Significado |
|---|---|
| `pendiente` | Solicitud local en espera de confirmación remota |
| `confirmada` | Reserva y pago registrados |
| `requiere_revision` | Operación que requiere revisión |

Para reproducir la prueba offline, utilizar una instalación vinculada y una salida con cupos. Desconectar internet, registrar una solicitud ficticia, comprobar su estado pendiente en la opción 4, restablecer la conexión con la aplicación abierta y verificar su confirmación. Consultar los totales de reservas y pagos en el proyecto de pruebas para confirmar la persistencia.

**Decisión H09/H14 (#20 y #26).** H09 tiene prioridad «Debe» y H14 conserva «Debería», según la [revisión de Nilson](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/26#issuecomment-7713683986). Ambas están programadas. El modo de instalación determina quién confirma. Sin vínculo, SQLite confirma sin internet y sin promesa de envío. Vinculado, incluso con internet, la solicitud se encola y Supabase confirma si siguen vigentes el precio, el pago completo y los cupos. Una caída de red no cambia de modo. Si la respuesta se pierde, se conserva la referencia porque el servidor podría haber registrado ya la venta. Un rechazo definitivo requiere revisión con el cliente. Ver [trazabilidad](docs/trazabilidad_y_revision.md).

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

## Actualización de una instalación vinculada

Para aplicar RF07 a un proyecto de pruebas ya instalado, revisar y ejecutar la versión completa de [05_operaciones_sincronizadas.sql](supabase/sql/05_operaciones_sincronizadas.sql) antes de reabrir las ventas. El script actualiza las funciones y los permisos del esquema. Conservar el origen vinculado y las claves locales. La regla remota se aplica al catálogo recibido por Supabase. Comprobar la sincronización del retiro antes de validar una solicitud remota. En una instalación exclusivamente local no se ejecutan scripts de Supabase.

## Pruebas del sistema

Las pruebas automatizadas utilizan servicios reales y, cuando corresponde, SQLite temporal, cuentas ficticias y claves aleatorias. Las pruebas HTTP controlan las respuestas mediante `httpx.MockTransport`; no utilizan credenciales ni proyectos reales. La lógica de recuperación, cifrado y almacenamiento pertenece al código del proyecto.

### Archivos de pruebas

La versión actual contiene **120 métodos de prueba**. Quince requieren Tk, CustomTkinter y una pantalla. Los resultados de `73778af` corresponden a las 82 pruebas de aquel commit. El 17/12/2026 se ejecutaron las 100 de `185a648`, las 114 de `de3b8c6`, que suma las pruebas del indicador de conexión, las 119 de `98903f6`, que suma las de los plazos de cancelación, y las 120 de `4ed21bb`, que suma la del aviso de bloqueo (ver evidencia de esa fecha). Entre los cambios están la prueba de retiro de destinos, dos pruebas de controladores gráficos y la validación de la segunda entrada de contraseña.

| Archivo | Métodos |
|---|---:|
| [test_acceso.py](tests/test_acceso.py) | 6 |
| [test_atencion_cliente.py](tests/test_atencion_cliente.py) | 7 |
| [test_cifrado.py](tests/test_cifrado.py) | 4 |
| [test_concurrencia.py](tests/test_concurrencia.py) | 1 |
| [test_destinos.py](tests/test_destinos.py) | 7 |
| [test_guias.py](tests/test_guias.py) | 6 |
| [test_http_401.py](tests/test_http_401.py) | 3 |
| [test_idempotencia.py](tests/test_idempotencia.py) | 2 |
| [test_indicador_conexion.py](tests/test_indicador_conexion.py) | 12 |
| [test_indicador_integracion.py](tests/test_indicador_integracion.py) | 2 |
| [test_menus.py](tests/test_menus.py) | 3 |
| [test_paquetes_salidas.py](tests/test_paquetes_salidas.py) | 13 |
| [test_persona.py](tests/test_persona.py) | 4 |
| [test_postventa.py](tests/test_postventa.py) | 11 |
| [test_precio.py](tests/test_precio.py) | 6 |
| [test_rollback.py](tests/test_rollback.py) | 1 |
| [test_salidas_vigentes.py](tests/test_salidas_vigentes.py) | 14 |
| [test_solicitudes.py](tests/test_solicitudes.py) | 3 |
| [test_ventana.py](tests/test_ventana.py) | 15 |
| **Total** | **120** |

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
.\.venv\Scripts\python.exe -m unittest tests.test_guias tests.test_acceso tests.test_cifrado -v
```

### Evidencia automatizada del 15/12/2026

El commit `c4ab908` superó las 70 pruebas en una copia limpia con entorno virtual en 52,574 segundos. La suite utiliza SQLite temporal y respuestas HTTP controladas. Las [pruebas manuales de la issue #26](docs/evidencias/README.md) se documentan por separado. Las capturas no identifican el commit de la ejecución manual.

| Criterio | Resultado observado | Fecha | Commit de referencia |
|---|---|---|---|
| Suite de referencia | 70 de 70 pruebas aprobadas en 52,574 s con SQLite temporal y respuestas HTTP controladas | 15/12/2026 | `c4ab908` |
| Suite de la versión anterior | 45/45 | 15/12/2026 | `3881279` |
| Bloqueo al tercer fallo | La clave correcta se rechaza a los 299 s y funciona a los 300 s | 15/12/2026 | `ad9df6f` |
| Contraseña y sesión | Hashes bcrypt distintos, claves débiles rechazadas, cierre e inactividad bloquean operaciones | 15/12/2026 | `ad9df6f` |
| Datos y permisos | RUT recuperable con y sin puntos, cifrado de guías y rechazo a vendedor | 15/12/2026 | `ad9df6f` |
| Consultas parametrizadas | Texto especial guardado como dato, tabla accesible | 15/12/2026 | `ad9df6f` |
| H14 local | En espera y revisión no hay venta local. Reaplicar una confirmación conserva una reserva y un pago | 15/12/2026 | `ad9df6f` |

### Evidencia del 16/12/2026

| Criterio | Resultado observado | Fecha | Commit de referencia |
|---|---|---|---|
| Suite completa con Tkinter | 82 de 82 pruebas aprobadas en 78,5 s (Python 3.12 con Tk, Linux) | 16/12/2026 | `73778af` |
| Suite completa sin Tkinter | 82 ejecutadas, 75 aprobadas y 7 omitidas por falta de Tk (Python 3.14, Linux) | 16/12/2026 | `73778af` |
| Clon limpio desde GitHub | En el equipo de Diego (Linux), con apoyo de IA registrado en la [bitácora](bitacora-ia/bitacora_diego_parte_3.md), se clonó `main`, se creó el entorno virtual, se instaló `requirements.txt` sin conflictos (`pip check`), se compiló, se configuró la cuenta inicial con `--configurar`, se inició y cerró sesión en la consola y se ejecutó la suite: 74 de 74 en 63,8 s. `git status` quedó vacío: `.env`, la base y los registros no entran al repositorio | 16/12/2026 | `df4f28f` |
| `--ventana` sin Tkinter | Aviso «La ventana necesita Tkinter y customtkinter…», sin traza, código de salida 1 | 16/12/2026 | `73778af` |
| `--ventana` con Tkinter | La ventana abre desde `main.py` y espera el inicio de sesión. [Figuras 22 a 25](docs/evidencias/README.md#issues-11-y-12--ventana-gráfica-por-rol-h13) | 16/12/2026 | `73778af` |

### Evidencia del 17/12/2026

| Criterio | Resultado observado | Fecha | Commit de referencia |
|---|---|---|---|
| Suite completa con Tkinter | 85 de 85 pruebas aprobadas en 82,9 s (Python 3.14 con Tk 8.6, CachyOS, equipo de Diego) | 17/12/2026 | `98f2d27` |
| Ventana con el diseño negro con naranjo | Inicio de sesión, inicio por rol, secciones y formularios revisados en capturas de la ventana real con datos ficticios en una base temporal | 17/12/2026 | `98f2d27` |
| Suite con la ampliación del 17/12 | 100 de 100 pruebas aprobadas en 104,0 s (Python 3.14 con Tk 8.6, CachyOS): clientes, comprobante, perfil, 48 horas, reportes de ventas, filtros y estados de salida | 17/12/2026 | [`185a648`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/185a648) |
| Suite con el indicador de conexión | 114 de 114 pruebas aprobadas en 128,9 s, ninguna omitida (Python 3.12 con Tk 8.6, Linux con pantalla virtual Xvfb). Ejecución de revisión con IA, registrada en la [bitácora de Francisco](bitacora-ia/bitacora_francisco_parte_3.md) | 17/12/2026 | [`de3b8c6`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/de3b8c6) |
| Suite con los plazos de cancelación | 119 de 119 pruebas aprobadas en 140,8 s, ninguna omitida (Python 3.12 con Tk 8.6, Linux con pantalla virtual Xvfb). Ejecución de revisión con IA, registrada en la [bitácora de Francisco](bitacora-ia/bitacora_francisco_parte_3.md) | 17/12/2026 | [`98903f6`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/98903f6) |
| Suite con el aviso de bloqueo corregido | 120 de 120 pruebas aprobadas en 123,3 s, ninguna omitida (Python 3.14 con Tk 8.6, CachyOS, equipo de Diego) | 17/12/2026 | [`4ed21bb`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/4ed21bb) |
| Ventana con los tres roles | Ventana real en el escritorio de Diego (CachyOS, Python 3.14 con Tk 8.6) con una base temporal de datos ficticios: superadministrador, administrador y vendedor entran, ven solo sus mosaicos, abren cada sección sin errores y cierran sesión. Se aprobó una cancelación, se consultó un reporte, se buscaron una reserva y un cliente, y el tercer intento fallido mostró la cuenta regresiva: 45 comprobaciones correctas. La revisión encontró que el inicio del superadministrador no cabía en el alto inicial de 680 px; se corrigió en [`c51333a`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/c51333a) y la suite volvió a aprobar las 120 pruebas | 17/12/2026 | [`c51333a`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/c51333a) |

### Evidencia del 18/12/2026

| Criterio | Resultado observado | Fecha | Commit de referencia |
|---|---|---|---|
| Primera reserva desde un clon nuevo (#27) | Diego clonó en una carpeta nueva, instaló, configuró el superadministrador, generó los datos de ejemplo y, en la consola, creó un vendedor, registró un cliente y confirmó una reserva de 1 cupo con pago de $20.000 en modo local (CachyOS, Python 3.14). **Tiempo total: 11 min 30 s, sobre la meta de cinco minutos.** El clonado tardó hasta 2 min 20 s por internet móvil (el repositorio pesa unos 15 MB con las imágenes y los archivos del informe); instalación, configuración y datos de ejemplo, cerca de 1 min 30 s; la consola, 7 min 30 s, casi todo en volver a ingresar datos mal escritos. La aplicación no se detuvo y su registro de errores quedó vacío. La reserva se hizo en la salida de 10 cupos; el rechazo del último cupo lo cubre `test_dos_vendedores_ultimo_cupo` | 18/12/2026 | [`cd604a6`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/cd604a6) |
| Sincronización con Supabase en un segundo equipo (H14) | Instalación limpia vinculada al proyecto de Supabase de Diego (CachyOS, Python 3.14.10). Un script de prueba escrito con IA, con los mismos servicios que la consola, hizo una venta con conexión, otra con el WiFi apagado y la reconexión. La primera la confirmó Supabase en 1 s. La segunda quedó pendiente sin descontar cupos y, al volver la red, Supabase la confirmó en 1 s, con una reserva y un pago por venta en la base local. 12 de 12 comprobaciones correctas. [Comparación con la prueba del 15/12](docs/evidencias/README.md#segunda-instalación-vinculada-18122026) | 18/12/2026 | [`1346cf0`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/1346cf0) |

Las [evidencias de H14](docs/evidencias/README.md) documentan la desconexión, la reconexión y el reintento de la función remota. El 18/12 la prueba se repitió en el equipo de Diego, con su propio proyecto ([evidencia del 18/12](#evidencia-del-18122026)). Quedan por comprobar el reenvío HTTP completo tras perder una respuesta y la competencia por el último cupo en Supabase. La demostración de la clase abstracta y el ensayo de defensa corresponden al equipo.

Para verificar la persistencia remota sin mostrar datos personales, usar consultas de solo lectura en el proyecto de pruebas:

```sql
SELECT COUNT(*) AS total_reservas FROM aventura.reserva;
SELECT COUNT(*) AS total_pagos, COALESCE(SUM(monto_clp), 0) AS total_clp
FROM aventura.pago;
```

Utilizar exclusivamente datos ficticios. No modificar la base habitual ni compartir información privada.

## Verificación pendiente de la actualización

| Criterio | Comprobación que debe registrar el equipo | Resultado |
|---|---|---|
| RF07 y RN06 | Publicar, vender, cotizar de nuevo, retirar un destino e intentar confirmar. Revisar oferta, historial, pagos y cupos en ambos modos. | Pendiente |
| H13 | Probar alta de cliente, venta, filtro, gestión del catálogo, confirmación de clave y posventa local. Revisar solicitudes en modo vinculado. | Pendiente |
| RNF08 | Comprobar el rechazo tras sincronizar el retiro, sin duplicar una venta ya confirmada. | Pendiente |
| H15 | Ejecutar la suite, registrar el commit y medir el tiempo hasta la primera venta desde un clon limpio. | Registrado: 120 pruebas en `c51333a` y primera venta en 11 min 30 s desde un clon de `cd604a6`, sobre la meta de cinco minutos ([evidencia del 18/12](#evidencia-del-18122026)) |

## Aceptación por criterio

Las filas con `ad9df6f` corresponden a la revisión de la integración. La prueba de almacenamiento cifrado de H14 se incorporó en `c4ab908`. Las capturas manuales identifican los resultados observados, pero no permiten atribuir la ejecución a un commit concreto. Las comprobaciones sin evidencia se indican como pendientes.

| Historia | Criterio | Resultado observado o pendiente | Fecha | Código de referencia |
|---|---|---|---|---|
| H01 | Esquema y ejecución local | SQLite temporal inicializado, sin servicios externos. Integridad comprobada tras rollback. | 15/12/2026 | `ad9df6f` |
| H01 | Texto parametrizado | O'Higgins se recupera completo. Nombre de destino con caracteres especiales se conserva sin alterar la tabla. | 15/12/2026 | `ad9df6f` |
| H02 | Primera cuenta | La preparación de la suite crea y autentica al superadministrador. | 15/12/2026 | `ad9df6f` |
| H02 | Permisos | ServicioUsuarios rechaza que el vendedor cree administradores. | 15/12/2026 | `ad9df6f` |
| H03 | Claves e identidad | Misma contraseña, hashes bcrypt distintos. Claves débiles rechazadas. Aviso idéntico para usuario inexistente y contraseña incorrecta. | 15/12/2026 | `ad9df6f` |
| H03 | Bloqueo | El tercer fallo bloquea. Con reloj de prueba a 299 s la clave correcta se rechaza y a 300 s se admite. | 15/12/2026 | `ad9df6f` |
| H03 | Cerrar sesión e inactividad | Acción protegida rechazada tras cerrar sesión o agotar 900 s. | 15/12/2026 | `ad9df6f` |
| H04 | Alta, edición y consulta | Se conservan los datos normalizados. El vendedor no puede gestionarlos. | 15/12/2026 | `ad9df6f` |
| H04 | Retiro y borrado | Un destino referenciado queda protegido. Se puede retirar y se excluye de los disponibles. | 15/12/2026 | `ad9df6f` |
| H05 | Agenda | El servicio rechaza fechas solapadas y días no habilitados. | 15/12/2026 | `ad9df6f` |
| H05 | Guías | Nombre, correo y teléfono cifrados y recuperables. Se rechazan días repetidos y datos inválidos. Se comprueban menú y permisos. | 15/12/2026 | `ad9df6f` |
| H06 | Recorrido | Paquete vacío rechazado. Orden y suma de entradas conservados. Retiro y borrado protegidos. | 15/12/2026 | `ad9df6f` |
| H06 | Salida | Rechazo de intervalo incorrecto, capacidad inválida y paquete retirado. Fallo intermedio revierte las escrituras. | 15/12/2026 | `ad9df6f` |
| H07 | Precio | $12.000 de entradas y $3.000 de gastos con margen del 25 % producen $20.000 por persona. Reparto fijo y redondeo comprobados. | 15/12/2026 | `ad9df6f` |
| H08 | Vigencia | Solo se ofrecen salidas publicadas futuras con cupos y paquete activo. Agotadas y vencidas siguen en el historial de salidas. | 15/12/2026 | `ad9df6f` |
| H09 | Cliente | RUT con guion y dígito correcto. Se encuentra con y sin puntos. Correo inválido rechazado. Se acepta un dominio distinto de Gmail. | 15/12/2026 | `ad9df6f` |
| H09 | Concurrencia | Dos solicitudes sobre el último cupo dejan una venta, un pago y un evento. | 15/12/2026 | `ad9df6f` |
| H09 | Transacción local | Un fallo al guardar el pago deja cero escrituras parciales. Se recupera el cupo y funciona la siguiente operación. | 15/12/2026 | `ad9df6f` |
| H09 | Pago y reintentos | Importe incorrecto rechazado. Mismo código y contenido conservan la venta. Contenido distinto rechazado. | 15/12/2026 | `ad9df6f` |
| H09 | Movilización y pago | Movilización opcional. Los importes de prueba se registran internamente sin transferencias bancarias. | 15/12/2026 | `ad9df6f` |
| H10 | RUT, código e historial | Dos formatos de RUT y el código recuperan la misma compra. Se prueban filtros por vendedor y paquete. El caso adicional de viaje pasado se registra por separado. | 15/12/2026 | `ad9df6f` |
| H10 | Salida pasada | La búsqueda por RUT y código se conserva cuando la salida deja de ofrecerse. Prueba aprobada. | 16/12/2026 | `df4f28f` |
| H11 | Corrección de observaciones | Otro vendedor puede corregir la observación. Se conserva el vendedor original y se admite el reintento de la venta. | 15/12/2026 | `ad9df6f` |
| H11 | Cancelación parcial | De tres cupos a $20.000 CLP se cancela uno. Se registra una devolución de $20.000 al medio original, quedan dos cupos activos y el ingreso neto es de $40.000. [Prueba de postventa](tests/test_postventa.py) | 15/12/2026 | `ad9df6f` |
| H11 | Total | Una solicitud pendiente conserva dos cupos. Aprobar devuelve $40.000 y deja diez libres. Rechazar mantiene la venta. Doble resolución bloqueada. | 15/12/2026 | `ad9df6f` |
| H11 | Alcance | Operaciones locales. Base vinculada rechaza la cancelación para evitar divergencia. | 15/12/2026 | `ad9df6f` |
| H12 | Período y ocupación | Dos cupos sobre diez dan 20 %. $60.000 menos $20.000 dan $40.000 netos. Al completar la devolución quedan $0 netos. Se verificó el costo estimado. | 15/12/2026 | `ad9df6f` |
| H12 | Autorización | Administrador y superadministrador consultan. Vendedor y rango inválido rechazados. | 15/12/2026 | `ad9df6f` |
| H13 | Consola por rol | Pruebas de menú con entradas controladas. Se listan salidas antes de pedir el ID. Se programa con dos destinos, se reserva, se cancela y se consulta un reporte. | 15/12/2026 | `ad9df6f` |
| H13 | RF25 · menú por rol en la ventana | El vendedor ve solo «Salidas disponibles» y «Buscar reserva»; el administrador, el catálogo, las cancelaciones y los reportes; el superadministrador, además, «Cuentas». [Figuras 22 a 25](docs/evidencias/README.md#issues-11-y-12--ventana-gráfica-por-rol-h13) | 16/12/2026 | `73778af` |
| H13 | Permiso en el servicio | Si un vendedor abre la vista de cuentas, el servicio la rechaza con «Tu cuenta no tiene permiso para administrar usuarios.» y la tabla queda vacía. | 16/12/2026 | `73778af` |
| H13 | Bloqueo y cierre de sesión en la ventana | Tres claves incorrectas y un usuario inexistente muestran el mismo aviso; la clave correcta se rechaza hasta los 300 s. Tras «Cerrar sesión» un reporte exige volver a entrar. | 16/12/2026 | `73778af` |
| H13 | Errores y SQL | La ventana muestra el texto de `ErrorAgencia`, nunca la traza. Ningún archivo de `presentacion/` contiene SQL. | 16/12/2026 | `73778af` |
| H14 | Solicitud cifrada | [La prueba de solicitudes](tests/test_solicitudes.py) comprueba que el contenido guardado no se interpreta directamente como JSON y se recupera al descifrarlo. | 15/12/2026 | `c4ab908` |
| H14 | Pendiente y revisión | Una solicitud pendiente o en revisión no registra un pago ni una reserva local. Mantiene el cupo disponible. | 15/12/2026 | `ad9df6f` |
| H14 | Confirmación repetida | El reintento en la función remota devolvió la misma respuesta y mantuvo los totales. [Figuras 09 a 11](docs/evidencias/README.md) | 15/12/2026 | Evidencia manual |
| H14 | Reconexión | La solicitud quedó pendiente sin descontar cupos. Tras la reconexión se registraron una reserva y un pago adicionales. [Figuras 01 a 08](docs/evidencias/README.md) | 15/12/2026 | Evidencia manual |
| H14 | Revalidación de cupos y precio | Ambos conflictos devolvieron `requiere_revision`. [Figuras 12 a 14](docs/evidencias/README.md#revalidación-de-cupos-y-precio) | 15/12/2026 | Evidencia manual |
| H14 | Instalación exclusivamente local | Se confirmó una reserva con un pago. La primera salida pasó de diez a nueve cupos y la segunda conservó el suyo. [Figuras 15 a 18](docs/evidencias/README.md#venta-en-una-instalación-exclusivamente-local) | 15/12/2026 | Evidencia manual |
| H14 | Segunda instalación vinculada | Otro equipo y otro proyecto de Supabase: venta con red confirmada, venta sin red pendiente sin descontar cupos y confirmada al reconectar, con una reserva y un pago por venta en la base local. [Evidencia del 18/12](#evidencia-del-18122026) | 18/12/2026 | `1346cf0` |
| H15 | Instalación limpia y secretos | Se instaló desde un clon limpio, se configuró la cuenta y se inició y cerró sesión en Linux. El archivo `.env` quedó fuera de Git. [Evidencia del 16/12](#evidencia-del-16122026). La prueba cronometrada se registra por separado en #27. | 16/12/2026 | `df4f28f` |
| H15 | Primera reserva cronometrada (#27) | Desde el inicio del clonado hasta el código de reserva: 11 min 30 s, sobre la meta de cinco minutos, sin errores de la aplicación. [Evidencia del 18/12](#evidencia-del-18122026) | 18/12/2026 | `cd604a6` |
| H15 | Rendimiento | RNF11 pendiente de medición en el equipo de demostración. El tiempo total de la suite no mide la latencia del sistema. | 15/12/2026 | `ad9df6f` |
| H16 | Reutilización | La nueva salida revalida guía, fechas y destinos. La anterior y sus ventas se conservan. | 15/12/2026 | `ad9df6f` |
| H16 | Filtros | Se comprueban fecha y cupos en el servicio del vendedor. El administrador filtra y reutiliza desde consola. | 15/12/2026 | `ad9df6f` |
| H16 | Filtros del vendedor y validación | Opción 8 y rechazo de fechas inválidas en el servicio. Pruebas aprobadas. | 16/12/2026 | `df4f28f` |
| H07 y H08 | Tarifas | El precio y el total de entradas publicados se conservan al editar una tarifa. Prueba aprobada. | 16/12/2026 | `df4f28f` |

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

La [bitácora consolidada de IA](bitacora-ia/bitacora_ia.md) resume las decisiones y las comprobaciones registradas en las diez partes del equipo.

| Integrante | Registros individuales |
|---|---|
| Diego Lagos | [Parte 1](bitacora-ia/bitacora_diego_parte_1.md) · [Parte 2](bitacora-ia/bitacora_diego_parte_2.md) · [Parte 3](bitacora-ia/bitacora_diego_parte_3.md) · [Parte 4](bitacora-ia/bitacora_diego_parte_4.md) |
| Francisco Aniñir | [Parte 1](bitacora-ia/bitacora_francisco_parte_1.md) · [Parte 2](bitacora-ia/bitacora_francisco_parte_2.md) · [Parte 3](bitacora-ia/bitacora_francisco_parte_3.md) |
| Matías Avello | [Parte 1](bitacora-ia/bitacora_matias_parte_1.md) · [Parte 2](bitacora-ia/bitacora_matias_parte_2.md) · [Parte 3](bitacora-ia/bitacora_matias_parte_3.md) |


## Contexto académico

Proyecto de la Evaluación Sumativa 4 de Programación Orientada a Objeto Seguro (TI3021), INACAP.

Referencias oficiales: [Python](https://docs.python.org/3/), [unittest](https://docs.python.org/3/library/unittest.html), [ABC](https://docs.python.org/3/library/abc.html), [SQLite Transactions](https://www.sqlite.org/lang_transaction.html), [HTTPX](https://www.python-httpx.org/) y, para Supabase, [API Keys](https://supabase.com/docs/guides/getting-started/api-keys), [Authentication Users](https://supabase.com/docs/guides/auth/users), [Database Functions](https://supabase.com/docs/guides/database/functions) y [Data API](https://supabase.com/docs/guides/api/creating-routes).
