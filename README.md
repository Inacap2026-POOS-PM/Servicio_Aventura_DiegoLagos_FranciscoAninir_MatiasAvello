
# Viajes Aventura · Sistema de gestión de paquetes turísticos

**TI3021 · Programación Orientada a Objeto Seguro · Evaluación Sumativa 4 · INACAP**

Aplicación de escritorio desarrollada en Python para la agencia **Viajes Aventura**, orientada a la gestión de destinos, paquetes turísticos, clientes, reservas, pagos, cancelaciones y devoluciones.

Cada paquete combina uno o más destinos y se programa en salidas con fecha, punto de encuentro, guía, precio y cupos disponibles.

Los vendedores atienden a los clientes y registran sus reservas. El cliente no necesita una cuenta en el sistema. El administrador gestiona el catálogo y el superadministrador administra las cuentas de acceso.

El sistema utiliza SQLite como base de datos local, permitiendo operar sin conexión a internet. La sincronización con Supabase (PostgreSQL) se contempla como una mejora correspondiente a H14.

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
| H01 | Base de datos SQLite y repositorios | Implementada |
| H02 | Gestión de cuentas y roles | Implementada |
| H03 | Inicio y cierre de sesión | Implementada |
| H04–H08 | Catálogo, destinos, guías, paquetes y precios | Pendiente de integración |
| H09 | Reservas y pagos | Pendiente de implementación |
| H10–H12 | Historial, cancelaciones y reportes | Pendiente de integración |
| H13 | Interfaz gráfica | Pendiente de integración |
| H14 | Sincronización con Supabase | Infraestructura HTTP preparada |
| H15 | Documentación y pruebas | En desarrollo |
| H16 | Filtros y reutilización de paquetes | Pendiente |

La versión actual permite utilizar mediante consola las funcionalidades de acceso y administración de cuentas. La interfaz gráfica y las demás funcionalidades se incorporarán durante el desarrollo.

## Tecnologías utilizadas

| Tecnología | Propósito |
|---|---|
| Python | Lenguaje de programación |
| SQLite | Persistencia local de datos |
| Supabase / PostgreSQL | Persistencia remota prevista para H14 |
| bcrypt | Hash de contraseñas con sal |
| cryptography | Cifrado de datos personales mediante Fernet |
| HMAC-SHA256 | Índices seguros para búsquedas de datos protegidos |
| python-dotenv | Gestión de configuración privada |
| HTTPX | Comunicación HTTP con servicios externos |
| SSL/TLS | Verificación segura de certificados |
| unittest | Pruebas automatizadas |
| Git y GitHub | Control de versiones y trabajo colaborativo |
| CustomTkinter | Interfaz gráfica prevista para H13 |

## Estructura del proyecto

```text
Servicio_Aventura/
│
├── aplicacion/       # Arranque y servicios de aplicación
├── dominio/          # Entidades y excepciones del sistema
├── infraestructura/ # Repositorios, seguridad y conexión externa
├── presentacion/     # Consola e interfaz de usuario
├── sqlite/           # Esquema y conexión de la base local
├── supabase/         # Scripts de la base remota
├── docs/             # Requerimientos, diagramas y planificación
├── bitacora-ia/      # Registros individuales del uso de IA
├── Informe/         # Documentación del informe técnico
├── main.py          # Punto de entrada del sistema
├── requirements.txt # Dependencias de Python
├── .env.example     # Plantilla de configuración
├── .gitignore       # Exclusión de archivos privados y locales
└── README.md        # Documentación principal
```

La carpeta `tests/` se incorporará como parte de H15 para mantener las pruebas automatizadas del sistema.

El archivo `main.py` se limita a ejecutar la aplicación. La inicialización de los componentes se realiza desde `aplicacion/arranque.py`, manteniendo la separación de responsabilidades.

## Seguridad del sistema

### Autenticación y autorización

- Contraseñas protegidas mediante bcrypt con sal.
- Validación de contraseñas antes de registrarlas.
- Mínimo de ocho caracteres, una letra y un número.
- Bloqueo temporal después de tres intentos fallidos.
- Duración del bloqueo de cinco minutos.
- Expiración de sesión por quince minutos de inactividad, comprobada al solicitar operaciones protegidas.
- Validación de roles y permisos desde los servicios.
- Mensajes genéricos ante errores de autenticación.

### Protección de datos

- Cifrado de datos personales mediante Fernet.
- Índices HMAC-SHA256 para búsquedas de información protegida.
- Consultas SQL estáticas y parametrizadas.
- Prevención de inyecciones SQL.
- Restricciones de integridad en SQLite.
- Transacciones y rollback ante fallos.
- Creación de tablas e índices mediante IF NOT EXISTS.
- Control de versiones del esquema local.

### Manejo de errores

- Excepciones específicas según el tipo de operación.
- Excepciones personalizadas del dominio.
- Liberación controlada de recursos.
- Mensajes comprensibles sin revelar consultas SQL, rutas internas, credenciales ni información técnica innecesaria.
- No se utilizan capturas indiscriminadas de excepciones ni bloques except: pass.

### Comunicación HTTP

La infraestructura preparada para Supabase contempla:

- Autenticación mediante Bearer Token.
- Timeout de conexión de cinco segundos.
- Timeout de lectura y escritura de diez segundos.
- Hasta tres intentos para consultas con errores recuperables.
- Espera progresiva entre reintentos.
- Manejo de códigos de estado HTTP.
- Renovación controlada del token cuando corresponda.
- Prevención de reintentos automáticos inseguros en escrituras.
- Verificación de certificados y nombre del servidor mediante TLS.

La autenticación remota y la sincronización efectiva de operaciones se integrarán durante H14.

## Cómo ejecutar

### 1. Requisitos previos

- Python 3.11 o posterior.
- SQLite 3.37 o posterior.
- Git.
- Visual Studio Code (recomendado para el desarrollo).
- Conexión a internet para descargar el repositorio e instalar las dependencias.

Una vez instalado, el núcleo local puede funcionar sin conexión a internet.

### 2. Clonar el repositorio

Desde PowerShell o la terminal de Visual Studio Code:

```powershell
git clone https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello.git
```

Ingresar a la carpeta del proyecto:

```powershell
cd Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello
```

### 3. Verificar Python y SQLite

```powershell
py -3 --version
```

```powershell
py -3 -c "import sqlite3; print(sqlite3.sqlite_version)"
```

### 4. Crear el entorno virtual

```powershell
py -3 -m venv .venv
```

Activar el entorno virtual:

```powershell
.\.venv\Scripts\Activate.ps1
```

Si PowerShell impide ejecutar el script de activación, no es necesario modificar las políticas de seguridad del equipo. Se puede utilizar directamente el ejecutable de Python ubicado en el entorno virtual.

### 5. Instalar las dependencias

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Verificar la compatibilidad de las dependencias instaladas:

```powershell
.\.venv\Scripts\python.exe -m pip check
```

### 6. Configurar el sistema por primera vez

En una instalación nueva, ejecutar:

```powershell
.\.venv\Scripts\python.exe main.py --configurar
```

El sistema prepara automáticamente:

- Las claves locales de cifrado e índices HMAC.
- El archivo privado .env.
- La carpeta datos_locales/.
- La base de datos SQLite.
- Las tablas e índices correspondientes.

A continuación, se solicitarán los datos de la primera cuenta:

- Nombre de usuario.
- Nombre completo.
- Teléfono.
- Correo electrónico.
- Contraseña.
- Confirmación de contraseña.

Esta cuenta tendrá el rol de superadministrador y permitirá administrar las demás cuentas del sistema.

No existen credenciales predeterminadas.

**Importante:** no copiar manualmente .env.example como un archivo .env vacío antes de ejecutar el asistente de configuración inicial.

### 7. Iniciar el sistema

```powershell
.\.venv\Scripts\python.exe main.py
```

La versión actual muestra un menú por consola para iniciar sesión.

El superadministrador dispone de las siguientes opciones:

1. Listar cuentas.
2. Crear cuentas.
3. Modificar cuentas.
4. Desactivar cuentas.
5. Cerrar sesión mediante la opción 0.

Los usuarios con rol de vendedor o administrador pueden iniciar y cerrar sesión. Sus funciones específicas se integrarán en las historias correspondientes.

### 8. Consultar las opciones de ejecución

```powershell
.\.venv\Scripts\python.exe main.py --help
```

### 9. Cerrar el entorno virtual

Si el entorno virtual fue activado previamente:

```powershell
deactivate
```

## Configuración privada

El archivo .env.example documenta las variables utilizadas por el proyecto.

| Variable | Propósito |
|---|---|
| AVENTURA_CLAVE_CIFRADO | Clave para proteger datos mediante Fernet |
| AVENTURA_CLAVE_INDICE | Clave independiente para índices HMAC |
| SUPABASE_URL | Dirección del proyecto Supabase |
| SUPABASE_PUBLISHABLE_KEY | Clave publicable del proyecto Supabase |
| SUPABASE_SSLROOTCERT | Ruta del certificado CA, cuando corresponda |

Las dos primeras claves se generan automáticamente durante la configuración inicial.

Las variables de Supabase se configurarán cuando se integre la comunicación remota. No son necesarias para utilizar el núcleo local.

El archivo .env real no debe subirse a GitHub. Tampoco deben publicarse claves privadas, tokens, credenciales administrativas ni archivos con datos personales.

## Base de datos local

La base de datos se genera automáticamente en:

```text
datos_locales/viajes_aventura.sqlite3
```

El esquema se encuentra en:

```text
sqlite/esquema_local.sql
```

Contiene once tablas de negocio y una tabla de soporte para la sincronización.

La inicialización conserva los registros existentes y controla la versión del esquema.

Los archivos locales de la base de datos y el archivo .env están excluidos del repositorio mediante .gitignore.

Para respaldar una instalación existente, se debe conservar de forma segura tanto la base de datos como sus claves originales de cifrado e índices. No se deben generar claves nuevas para intentar acceder a datos previamente cifrados.

## Pruebas del sistema

Las pruebas se organizan de acuerdo con los criterios de aceptación del backlog y los requerimientos no funcionales.

| Área | Comprobaciones |
|---|---|
| SQLite | Creación de tablas, integridad, persistencia y rollback |
| Usuarios | Creación, modificación, desactivación y permisos |
| Autenticación | Inicio de sesión, bloqueo, expiración y cierre de sesión |
| Seguridad | Hash, cifrado, HMAC e inyección SQL |
| HTTP | Timeout, códigos de estado, reintentos y renovación de token |
| TLS | Verificación de certificados |
| Arquitectura | Separación de responsabilidades e inicialización |

Una vez incorporada la carpeta tests/ al repositorio, las pruebas podrán ejecutarse mediante:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Las comprobaciones HTTP mediante respuestas simuladas no sustituyen las pruebas de conexión contra una instancia real de Supabase.

Los resultados y evidencias de aceptación se consolidarán durante H15.

## Buenas prácticas de desarrollo

- Mantener la separación de responsabilidades entre las capas del sistema.
- Validar los datos antes de procesarlos.
- Utilizar consultas parametrizadas.
- Capturar excepciones específicas.
- Evitar ocultar errores mediante bloques vacíos.
- No desactivar la verificación de certificados TLS.
- Configurar timeout en las solicitudes HTTP.
- Utilizar dependencias legítimas y revisar su compatibilidad.
- Mantener los secretos fuera del repositorio.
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

## Contexto académico

Proyecto desarrollado para la Evaluación Sumativa 4 de la asignatura Programación Orientada a Objeto Seguro, correspondiente a la carrera de Ingeniería en Informática de INACAP.
