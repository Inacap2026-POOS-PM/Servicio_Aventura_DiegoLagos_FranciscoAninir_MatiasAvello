
# 02 · Diagrama de clases

Está dividido en dos partes: **dominio** (las clases del negocio) y **servicios e infraestructura** (cómo se guardan los datos, se ejecutan las operaciones y se protege el acceso).

Las pantallas utilizan los servicios de aplicación y las reglas del dominio. Los repositorios concentran las operaciones de persistencia y la infraestructura gestiona la seguridad y la comunicación externa.

```text
presentacion/  →  aplicacion/  →  dominio/
                      ↓
               infraestructura/  →  sqlite/
                      ↓
               Supabase (API REST sobre HTTPS)
```

Visibilidad: `-` privado · `#` protegido · `+` público.

Notación adicional:

- `<<abstract>>`: clase abstracta.
- `<<enumeration>>`: enumeración.
- `<<pendiente>>`: clase contemplada en el diseño, todavía no implementada.
- `<<property>>`: propiedad calculada.
- `*` después de un método: método abstracto.

Los atributos públicos de las entidades implementadas se representan de acuerdo con el código Python. Las entidades que utilizan `dataclass(frozen=True)` impiden la modificación ordinaria de sus atributos después de su creación.

## 2.1 Dominio (`dominio/`)

El **paquete** describe el recorrido y los destinos que se visitan. La **salida** establece cuándo se ofrece, su precio y capacidad. Cada reserva corresponde a una salida, un cliente y el vendedor responsable.

La clase abstracta `Persona` define un contrato común mediante el método abstracto `tipo()`.

Las clases `Usuario` y `Cliente` heredan de `Persona` y proporcionan diferentes implementaciones del método. La clase `Guia` contempla la misma estructura en el diseño, pendiente de integración con el catálogo.

El objeto `Usuario` representa una cuenta autenticada. Los datos personales necesarios para crear o modificar una cuenta se gestionan mediante `DatosCuenta`, evitando incorporar información innecesaria en el objeto de sesión.

```mermaid
classDiagram
    direction TB

    class Persona {
        <<abstract>>
        +tipo()* str
    }

    class Usuario {
        +id_usuario: int
        +nombre_usuario: str
        +rol: Rol
        +activo: bool
        +tipo() str
        +puede_administrar_cuentas() bool
    }

    class Rol {
        <<enumeration>>
        SUPERADMINISTRADOR
        ADMINISTRADOR
        VENDEDOR
    }

    class DatosCuenta {
        +nombre_usuario: str
        +nombre: str
        +telefono: str
        +correo: str
        +normalizados() DatosCuenta
    }

    class Cliente {
        +nombre: str
        +apellido: str
        +rut: str
        +telefono: str
        +correo: str
        +id_cliente: int
        +tipo() str
        +normalizado() Cliente
    }

    
    class Guia {
        +nombre: str
        +telefono: str
        +correo: str
        +dias_habilitados: tuple
        +id_guia: int
        +tipo() str
        +normalizado() Guia
        +esta_libre(inicio, fin, ocupaciones) bool
    }


    class Destino {
        <<pendiente>>
        -id_destino: int
        -nombre: str
        -descripcion: str
        -ubicacion: str
        -entrada_clp: int
        -disponible: bool
        +validar() bool
    }

    class Paquete {
        <<pendiente>>
        -id_paquete: int
        -nombre: str
        -descripcion: str
        -destinos: list~Destino~
        -activo: bool
        +agregar_destino(destino) None
        +calcular_entradas() int
    }

    class Salida {
        <<pendiente>>
        -id_salida: int
        -inicio: date
        -termino: date
        -lugar: str
        -cupo_maximo: int
        -entradas_clp: int
        -gasto_var_clp: int
        -gasto_fijo_clp: int
        -pax_previstos: int
        -margen_pct: float
        -precio_clp: int
        -estado: str
        +calcular_precio() int
        +cupos_disponibles() int
    }

    class Cotizacion {
        +id_salida: int
        +cantidad: int
        +precio_unit_clp: int
        +cupos_disponibles: int
        +total_clp: int
    }

    class SolicitudReserva {
        +id_salida: int
        +id_cliente: int
        +cantidad: int
        +precio_unit_clp: int
        +pago: Pago
        +observaciones: str
        +movilizacion: bool
        +codigo: str
        +validada() SolicitudReserva
    }

    class Reserva {
        +id_reserva: int
        +codigo: str
        +id_salida: int
        +id_cliente: int
        +id_vendedor: int
        +cantidad_inicial: int
        +precio_unit_clp: int
        +fecha: str
        +estado: str
        +total_clp: int
    }

    class Pago {
        +monto_clp: int
        +medio: str
        +validar_importe(total_clp) None
    }

    class Cancelacion {
        <<pendiente>>
        -tipo: str
        -cantidad: int
        -motivo: str
        -estado: str
        -fecha: datetime
        +aprobar(decisor) None
        +rechazar(decisor, motivo) None
    }

    class Devolucion {
        <<pendiente>>
        -monto_clp: int
        -fecha: datetime
        +calcular_importe() int
    }

    Persona <|-- Usuario
    Persona <|-- Cliente
    Persona <|-- Guia

    Usuario --> Rol : tiene

    Paquete "0..*" o-- "1..*" Destino : incluye
    Paquete "1" --> "0..*" Salida : se programa en
    Guia "1" --> "0..*" Salida : guia
    Salida "1" --> "0..*" Reserva : recibe
    Cliente "1" --> "0..*" Reserva : compra
    Usuario "1" --> "0..*" Reserva : vende

    Cotizacion ..> Salida : consulta
    SolicitudReserva ..> Cotizacion : utiliza
    SolicitudReserva "0..*" --> "1" Pago : incluye datos
    SolicitudReserva ..> Reserva : origina

    Reserva "1" *-- "1" Pago : se paga con
    Reserva "1" --> "0..*" Cancelacion : puede tener
    Usuario "1" --> "0..*" Cancelacion : solicita o resuelve
    Cancelacion "1" *-- "0..1" Devolucion : origina
    Pago "1" --> "0..*" Devolucion : se devuelve por

    note for Persona "Contrato abstracto mediante ABC y abstractmethod"
    note for Usuario "Cuenta autenticada; no contiene contrasenas ni hashes"
    note for Cliente "Validacion de RUT, contacto y correo en normalizado()"
    note for SolicitudReserva "Movilizacion opcional. Codigo unico por solicitud."
    note for Cotizacion "total_clp es una propiedad calculada"
    note for Reserva "total_clp es una propiedad calculada"
    note for Guia "Valida contacto, dias habilitados y solapamiento de fechas"
```

### Relaciones principales

| Relación | Tipo y multiplicidad | Uso en el sistema |
|---|---|---|
| Persona – Usuario | Generalización o herencia | Usuario implementa el comportamiento abstracto de Persona. |
| Persona – Cliente | Generalización o herencia | Cliente implementa el comportamiento abstracto de Persona. |
| Persona – Guia | Generalización o herencia prevista | Guia implementará el contrato común al integrarse con el catálogo. |
| Usuario – Rol | Asociación | Cada cuenta posee un rol autorizado dentro del sistema. |
| Paquete – Destino | Agregación · muchos a muchos | Un paquete publicado combina uno o más destinos. Un destino puede pertenecer a varios paquetes. |
| Paquete – Salida | Asociación · 1 a 0..* | Un recorrido puede programarse varias veces. Cada salida conserva sus fechas, cupos y precio. |
| Guia – Salida | Asociación · 1 a 0..* | Cada salida requiere un guía disponible. Sus fechas no deben coincidir con otra asignación incompatible. |
| Salida – Reserva | Asociación · 1 a 0..* | Cada reserva corresponde a una salida específica. |
| Cliente – Reserva | Asociación · 1 a 0..* | Un cliente puede realizar múltiples reservas. |
| Usuario – Reserva | Asociación · 1 a 0..* | Un vendedor puede registrar múltiples reservas. |
| Reserva – Pago | Composición · 1 a 1 | Una reserva confirmada posee un pago completo asociado. |
| Reserva – Cancelacion | Asociación · 1 a 0..* | Una reserva puede tener varias cancelaciones. |
| Cancelacion – Devolucion | Composición · 1 a 0..1 | Una cancelación aprobada puede originar una devolución asociada. |
| Pago – Devolucion | Asociación · 1 a 0..* | Una devolución corresponde al pago original de la reserva. |

### Justificación de las composiciones

**Reserva – Pago**

Una reserva confirmada requiere un pago completo asociado. El registro persistente del pago depende de la existencia de una reserva válida.

En modo local, la reserva, el pago y su evento correspondiente se guardan dentro de una misma transacción SQLite. Si falla alguna escritura, se revierte la operación completa.

En modo sincronizado, PostgreSQL registra la reserva y el pago dentro de la operación de confirmación remota.

La composición representa la dependencia del pago registrado respecto de la reserva confirmada dentro del modelo de negocio.

El objeto Python `Pago` utilizado en `SolicitudReserva` representa los datos del pago antes de su persistencia, por lo que puede existir temporalmente antes de confirmar una reserva.

La composición no implica eliminar automáticamente registros históricos ni pagos mediante operaciones destructivas.

**Cancelacion – Devolucion**

Una devolución se encuentra asociada a una cancelación aprobada.

La devolución no constituye una operación independiente del proceso de cancelación.

Una cancelación pendiente o rechazada puede no tener devolución, por lo que se utiliza la multiplicidad `0..1`.

Esta composición corresponde al diseño de la funcionalidad de cancelaciones y devoluciones, cuya integración está pendiente.

### Alcance de las clases de dominio

| Clase | Archivo | Estado actual |
|---|---|---|
| Persona | `dominio/persona.py` | Implementada |
| Usuario | `dominio/usuario.py` | Implementada |
| Rol | `dominio/usuario.py` | Implementada |
| DatosCuenta | `dominio/usuario.py` | Implementada |
| Cliente | `dominio/cliente.py` | Implementada |
| Guia | Pendiente de definición de archivo de dominio | Pendiente; persistencia disponible |
| Destino | `dominio/destino.py` | Pendiente de implementación de la clase |
| Paquete | `dominio/paquete.py` | Pendiente de implementación de la clase |
| Salida | `dominio/salida.py` | Pendiente de implementación de la clase |
| Cotizacion | `dominio/reserva.py` | Implementada |
| SolicitudReserva | `dominio/reserva.py` | Implementada |
| Reserva | `dominio/reserva.py` | Implementada |
| Pago | `dominio/pago.py` | Implementada |
| Cancelacion | `dominio/cancelacion.py` | Pendiente de implementación de la clase |
| Devolucion | `dominio/devolucion.py` | Pendiente de implementación de la clase |

Las clases identificadas como pendientes pertenecen al diseño previsto del sistema y no deben considerarse implementadas únicamente porque exista su tabla o archivo correspondiente.

La persistencia de destinos, guías, paquetes y salidas se encuentra disponible mediante los repositorios y el script de datos de ejemplo.

La definición definitiva de las funcionalidades que quedarán fuera de la entrega del 18/12 deberá acordarse con el equipo y el docente.

### Consideraciones de implementación

- `Cliente.id_cliente` es opcional antes del registro en la base de datos.
- `SolicitudReserva.movilizacion` admite un valor booleano o ausencia de información.
- `Cotizacion.total_clp` y `Reserva.total_clp` son propiedades calculadas.
- Las validaciones de RUT, correo y contacto se reutilizan mediante funciones del dominio.
- Los nombres de las clases pendientes corresponden al diseño previsto y podrán ajustarse durante su implementación.
- El diagrama representa relaciones de negocio aunque algunas de ellas se materialicen mediante identificadores y claves foráneas en lugar de referencias directas entre objetos.

## 2.2 Servicios e infraestructura (`aplicacion/`, `infraestructura/`, `sqlite/`)

Los servicios de aplicación coordinan las reglas de negocio y verifican los permisos correspondientes.

Los repositorios ejecutan las operaciones de persistencia utilizando consultas SQL parametrizadas.

El sistema admite dos modos de funcionamiento:

- **Modo local:** SQLite confirma la reserva, el pago y el evento asociado dentro de una misma transacción.
- **Modo sincronizado:** SQLite conserva la solicitud pendiente de confirmación. Supabase verifica la disponibilidad, el precio y la autorización, y registra la reserva y el pago cuando corresponde. El resultado confirmado se incorpora posteriormente a SQLite.

La arquitectura contempla una instalación local autorizada por proyecto remoto.

El sincronizador utiliza la API REST sobre HTTPS, conserva las solicitudes pendientes y aplica mecanismos de recuperación controlada ante fallos de comunicación o autenticación.

```mermaid
classDiagram
    direction TB

    class ServicioAcceso {
        +base: ConexionSQL
        -_sesion
        -_hash_neutro
        +iniciar_sesion(usuario, clave) Usuario
        +exigir_sesion(con) Usuario
        +actual() Usuario
        +cerrar_sesion() None
    }

    class ServicioUsuarios {
        +acceso: ServicioAcceso
        +base: ConexionSQL
        +seguridad: Seguridad
        +repo: RepositorioUsuarios
        +revisar_instalacion() bool
        +crear_superadministrador(datos, clave) int
        +crear_usuario(datos, rol, clave) int
        +modificar(identificador, datos, rol, clave_nueva) None
        +desactivar(identificador) None
        +listar() list
        +datos_edicion(identificador) tuple
        -_autorizar(con) None
        -_proteger(datos) tuple
    }

    class ServicioClientes {
        +acceso: ServicioAcceso
        +base: ConexionSQL
        +seguridad: Seguridad
        +repo: RepositorioClientes
        +registrar(cliente) int
        +buscar_por_rut(rut) Cliente
        -_autorizar(con) None
    }

    class ServicioCatalogo {
        <<pendiente>>
        +gestionar_destino(datos) int
        +gestionar_guia(datos) int
        +crear_paquete(datos) int
        +programar_salida(datos) int
        +listar_salidas_vigentes() list
    }

    class ServicioReservas {
        +acceso: ServicioAcceso
        +base: ConexionSQL
        +seguridad: Seguridad
        +repo: RepositorioReservas
        +cotizar(id_salida, cantidad) Cotizacion
        +confirmar(solicitud) Reserva
        -_autorizar(con)
        -_cotizar(con, id_salida, cantidad) Cotizacion
        -_comprobar_repeticion(fila, solicitud, vendedor) None
    }

    class ServicioReservasRemotas {
        +sincronizador: SincronizadorSupabase
        +confirmar(solicitud) ResultadoSolicitud
        +listar_solicitudes() list
    }

    class ResultadoSolicitud {
        +codigo: str
        +estado: str
        +cantidad_inicial: int
        +total_clp: int
    }

    class ServicioCancelaciones {
        <<pendiente>>
        +cancelar_parcial(reserva, cantidad, motivo)
        +solicitar_total(reserva, motivo)
        +resolver(cancelacion, aprobar)
    }

    class ServicioReportes {
        <<pendiente>>
        +ocupacion(periodo) list
        +ingresos_netos(periodo) list
        +resultado_por_salida(periodo) list
    }

    class Seguridad {
        -_cifrador
        -_clave_indice
        +cargar(carpeta) Seguridad
        +preparar_entorno(carpeta, ruta_bd) None
        +hashear(clave) str
        +verificar(clave, hash_guardado) bool
        +cifrar(texto) str
        +descifrar(token) str
        +indice(campo, valor_normalizado) str
    }

    class RepositorioBase {
        +tabla: str
        +claves: tuple
        -_seleccionar
        -_insertar
        -_obligatorios
        -_opcionales
        +obtener(con, valores)
        +insertar(con, datos)
    }

    class RepositorioUsuarios {
        +inicial(con)
        +hay_cuentas(con) bool
        +por_nombre(con, nombre)
        +por_id(con, identificador)
        +listar(con) list
        +crear(con, datos, rol, hash_clave) int
        +actualizar(con, identificador, datos, rol, hash_nuevo) None
        +desactivar(con, identificador) None
        +registrar_intentos(con, identificador, fallos, hasta) None
    }

    class RepositorioClientes {
        +buscar_por_rut_idx(con, indice)
    }

    class RepositorioCatalogo {
        +destinos: RepositorioBase
        +guias: RepositorioBase
        +paquetes: RepositorioBase
        +recorrido: RepositorioBase
        +salidas: RepositorioBase
    }

    class RepositorioReservas {
        +reservas: RepositorioBase
        +pagos: RepositorioBase
        +operaciones: RepositorioBase
        +salida(con, identificador)
        +cliente_existe(con, identificador) bool
        +cupos_vendidos(con, id_salida) int
        +por_codigo(con, codigo)
    }

    class RepositorioCancelaciones {
        +cancelaciones: RepositorioBase
        +devoluciones: RepositorioBase
    }

    class RepositorioReportes {
        <<pendiente>>
    }

    class RepositorioSincronizacion {
        +base: ConexionSQL
        +inicializar() None
        +configuracion(con)
        +existe_vinculo(base) bool
        +guardar_credencial(con, proyecto, refresh_cif) None
        +solicitud(con, codigo)
        +insertar(con, codigo, vendedor, cliente, salida, solicitud_cif) None
        +pendientes(con, ahora, limite)
        +catalogo(con) dict
        +aplazar(con, codigo, hasta) None
        +finalizar(con, codigo, estado, respuesta_cif) None
        +por_vendedor(con, vendedor)
    }

    class ConexionSQL {
        +ruta: Path
        +espera: float
        +inicializar() None
        +transaccion(escritura) ContextManager
    }

    class SincronizadorSupabase {
        +base: ConexionSQL
        +seguridad: Seguridad
        +remoto: ConexionSupabase
        +repo: RepositorioSincronizacion
        +estado: str
        +estado_detallado: tuple
        -_token
        -_vence
        -_lock
        -_proximo
        -_fallos
        -_ultima_huella
        -_ultimo_envio_catalogo
        -_recuperacion_401
        +vincular(correo, clave) None
        +sincronizar(forzar) bool
        +iniciar() None
        +detener() None
        -_guardar_tokens(datos) None
        -_acceso_remoto(cfg) str
        -_huella_catalogo(catalogo) bytes
        -_requiere_envio_catalogo(huella, forzar) bool
        -_aplicar(solicitud, respuesta) None
    }

    class ConexionSupabase {
        +url: str
        +timeout
        -_clave
        -_tls
        -_transporte
        +desde_entorno() ConexionSupabase
        +iniciar_sesion_remota(correo, clave) dict
        +renovar_sesion(refresh_token) dict
        +consultar(tabla, token, parametros, renovar_token)
        +ejecutar_rpc(funcion, token, datos)
        -_solicitar(metodo, ruta, token, parametros, datos, renovar_token)
    }

    ServicioReservas <|-- ServicioReservasRemotas

    ServicioAcceso --> ConexionSQL : utiliza
    ServicioAcceso ..> RepositorioUsuarios
    ServicioAcceso ..> Seguridad

    ServicioUsuarios --> ServicioAcceso
    ServicioUsuarios --> RepositorioUsuarios
    ServicioUsuarios --> Seguridad

    ServicioClientes --> ServicioAcceso
    ServicioClientes --> RepositorioClientes
    ServicioClientes --> Seguridad

    ServicioCatalogo ..> RepositorioCatalogo

    ServicioReservas --> ServicioAcceso
    ServicioReservas --> RepositorioReservas
    ServicioReservas --> Seguridad

    ServicioReservasRemotas --> SincronizadorSupabase
    ServicioReservasRemotas ..> ResultadoSolicitud

    ServicioCancelaciones ..> RepositorioCancelaciones
    ServicioReportes ..> RepositorioReportes

    RepositorioBase <|-- RepositorioClientes

    RepositorioCatalogo "1" --> "5" RepositorioBase : reutiliza
    RepositorioReservas "1" --> "3" RepositorioBase : reutiliza
    RepositorioCancelaciones "1" --> "2" RepositorioBase : reutiliza

    RepositorioBase ..> ConexionSQL : recibe conexion
    RepositorioUsuarios ..> ConexionSQL : recibe conexion

    SincronizadorSupabase --> ConexionSQL
    SincronizadorSupabase --> Seguridad
    SincronizadorSupabase --> RepositorioSincronizacion
    SincronizadorSupabase --> ConexionSupabase
    SincronizadorSupabase ..> RepositorioReservas

    RepositorioSincronizacion --> ConexionSQL

    note for Seguridad "bcrypt con sal. Fernet para cifrado. HMAC-SHA256 para indices."
    note for ConexionSQL "BEGIN IMMEDIATE para escrituras. COMMIT o rollback."
    note for ServicioReservas "Revalida cupos y registra reserva y pago en una transaccion."
    note for ServicioReservasRemotas "Guarda solicitudes pendientes; Supabase confirma."
    note for SincronizadorSupabase "Huella SHA-256, recuperacion HTTP 401 y control de concurrencia."
    note for ConexionSupabase "API REST sobre HTTPS. Configuracion externa al codigo."
```

### Archivos y clases correspondientes

| Archivo | Clase |
|---|---|
| `aplicacion/servicio_acceso.py` | ServicioAcceso |
| `aplicacion/servicio_usuarios.py` | ServicioUsuarios |
| `aplicacion/servicio_clientes.py` | ServicioClientes |
| `aplicacion/servicio_reservas.py` | ServicioReservas |
| `aplicacion/servicio_reservas_remotas.py` | ServicioReservasRemotas, ResultadoSolicitud |
| `aplicacion/servicio_catalogo.py` | ServicioCatalogo, pendiente |
| `aplicacion/servicio_cancelaciones.py` | ServicioCancelaciones, pendiente |
| `aplicacion/servicio_reportes.py` | ServicioReportes, pendiente |
| `infraestructura/seguridad.py` | Seguridad |
| `infraestructura/repositorio_base.py` | RepositorioBase |
| `infraestructura/repositorio_usuarios.py` | RepositorioUsuarios |
| `infraestructura/repositorio_clientes.py` | RepositorioClientes |
| `infraestructura/repositorio_catalogo.py` | RepositorioCatalogo |
| `infraestructura/repositorio_reservas.py` | RepositorioReservas |
| `infraestructura/repositorio_cancelaciones.py` | RepositorioCancelaciones |
| `infraestructura/repositorio_reportes.py` | RepositorioReportes, pendiente |
| `infraestructura/repositorio_sincronizacion.py` | RepositorioSincronizacion |
| `infraestructura/sincronizador_supabase.py` | SincronizadorSupabase |
| `infraestructura/conexion_supabase.py` | ConexionSupabase |
| `sqlite/conexion_sql.py` | ConexionSQL |

### Consideraciones sobre los repositorios

RepositorioBase es una clase concreta que proporciona operaciones reutilizables de consulta e inserción mediante SQL parametrizado.

RepositorioClientes hereda de RepositorioBase y agrega la búsqueda mediante un índice protegido del RUT.

RepositorioCatalogo, RepositorioReservas y RepositorioCancelaciones reutilizan instancias de RepositorioBase para las diferentes tablas que administran.

RepositorioUsuarios implementa consultas específicas para la gestión de cuentas, roles, credenciales y control de intentos de acceso.

No todos los repositorios heredan de RepositorioBase. Esta distinción permite mantener el diagrama coherente con la implementación actual y evitar relaciones de herencia que no existen en el código.

### Manejo de excepciones

El dominio define excepciones específicas para representar diferentes tipos de errores.

```mermaid
classDiagram
    direction TB

    class Exception

    class ErrorAgencia
    class DatosInvalidos
    class AccesoDenegado
    class Conflicto
    class Almacenamiento
    class Configuracion
    class ErrorHTTP

    class SinCupos
    class SalidaNoDisponible
    class PrecioActualizado
    class PagoIncompleto
    class ClienteYaRegistrado

    Exception <|-- ErrorAgencia

    ErrorAgencia <|-- DatosInvalidos
    ErrorAgencia <|-- AccesoDenegado
    ErrorAgencia <|-- Conflicto
    ErrorAgencia <|-- Almacenamiento
    ErrorAgencia <|-- Configuracion
    ErrorAgencia <|-- ErrorHTTP

    Conflicto <|-- SinCupos
    Conflicto <|-- SalidaNoDisponible
    Conflicto <|-- PrecioActualizado
    Conflicto <|-- ClienteYaRegistrado

    DatosInvalidos <|-- PagoIncompleto
```

Las excepciones permiten separar los problemas de validación, autorización, disponibilidad, almacenamiento y comunicación.

Los formularios presentan mensajes comprensibles al usuario, mientras que los componentes de infraestructura gestionan los detalles técnicos de los errores controlados.

## 2.3 Cómo se aplican los cuatro pilares de la POO

### Abstracción

La clase Persona se define mediante `ABC` y contiene el método abstracto `tipo()`.

Establece un contrato que las clases concretas deben implementar.

No es posible instanciar Persona directamente.

```python
from abc import ABC, abstractmethod


class Persona(ABC):

    @abstractmethod
    def tipo(self) -> str:
        raise NotImplementedError
```

La abstracción permite trabajar con un comportamiento común sin depender de los detalles particulares de cada tipo de persona.

### Herencia

Usuario y Cliente heredan de Persona.

ServicioReservasRemotas hereda de ServicioReservas para reutilizar las operaciones comunes de autorización y cotización.

RepositorioClientes hereda de RepositorioBase para reutilizar las operaciones generales de persistencia.

La clase Guia contempla heredar de Persona cuando se complete su implementación.

Estas relaciones permiten reutilizar comportamientos y especializar las responsabilidades de cada clase.

### Encapsulamiento

El sistema mantiene responsabilidades y datos separados entre las capas del proyecto.

- Seguridad protege las operaciones de hash, cifrado y generación de índices.
- ServicioAcceso administra la sesión y controla los permisos.
- Los repositorios concentran las consultas SQL.
- Las entidades implementadas mediante `dataclass(frozen=True)` restringen la modificación ordinaria de sus atributos.
- Los datos personales de Cliente y DatosCuenta se excluyen de la representación automática mediante `repr=False`.
- Las claves privadas y tokens no se incorporan al código fuente.

Los atributos que comienzan con un guion bajo representan detalles internos por convención de Python.

El encapsulamiento no sustituye los mecanismos de autorización, cifrado ni las restricciones de la base de datos.

### Polimorfismo

Usuario y Cliente implementan el mismo método `tipo()` con resultados diferentes.

```python
def identificar_persona(persona: Persona) -> str:
    return persona.tipo()
```

La función puede recibir cualquier instancia concreta que cumpla el contrato de Persona.

| Clase | Resultado de tipo() | Estado |
|---|---|---|
| Usuario | `usuario` | Implementado |
| Cliente | `cliente` | Implementado |
| Guia | `guia` | Previsto |

También existe especialización del comportamiento de confirmación mediante ServicioReservas y ServicioReservasRemotas.

La implementación local confirma mediante una transacción SQLite.

La implementación remota registra una solicitud pendiente para su posterior confirmación mediante Supabase.

## 2.4 Integridad y seguridad de las operaciones

### Confirmación local de reservas

El servicio realiza las siguientes operaciones:

1. Verifica la sesión y el rol del vendedor.
2. Valida los datos de la solicitud.
3. Comprueba si el código de operación ya fue registrado.
4. Verifica la existencia del cliente.
5. Revalida la disponibilidad y el precio de la salida.
6. Comprueba que el pago corresponda al importe completo.
7. Registra la reserva y el pago.
8. Registra el evento asociado.
9. Confirma la transacción.

La utilización de `BEGIN IMMEDIATE` permite controlar la escritura concurrente en SQLite.

Si ocurre un fallo durante el almacenamiento, la transacción revierte las escrituras realizadas.

### Confirmación remota de reservas

En modo sincronizado:

1. El vendedor registra una solicitud válida.
2. La solicitud se guarda cifrada en SQLite.
3. El sincronizador comprueba la conexión y la sesión remota.
4. El catálogo local se envía cuando corresponde.
5. Se solicita la confirmación mediante una función RPC.
6. PostgreSQL verifica la autorización, disponibilidad, precio e importe.
7. La reserva y el pago se registran si la operación cumple las condiciones.
8. El resultado confirmado se incorpora a SQLite.

Una solicitud pendiente no representa un pago registrado ni una reserva definitivamente confirmada.

### Idempotencia

Cada solicitud utiliza un código único.

Cuando se reintenta una operación con el mismo código y los mismos datos, el servicio local recupera el resultado previamente registrado.

Si se intenta reutilizar el código con información diferente, la operación se rechaza.

La confirmación remota también incorpora mecanismos de identificación de operaciones para evitar duplicaciones.

La idempotencia del servicio local fue comprobada mediante pruebas automatizadas. La prueba específica de reintentos directos contra PostgreSQL permanece pendiente.

## 2.5 Pruebas relacionadas con el diagrama

| Prueba | Archivo | Objetivo |
|---|---|---|
| Abstracción | `tests/test_persona.py` | Comprobar que Persona no pueda instanciarse directamente. |
| Herencia | `tests/test_persona.py` | Verificar que Usuario y Cliente sean instancias de Persona. |
| Polimorfismo | `tests/test_persona.py` | Verificar resultados diferentes del método tipo(). |
| Permisos y validaciones | `tests/test_persona.py` | Comprobar que los comportamientos anteriores se mantengan. |
| Concurrencia | `tests/test_concurrencia.py` | Evitar dos ventas simultáneas del último cupo en SQLite. |
| Rollback | `tests/test_rollback.py` | Evitar registros incompletos ante un fallo durante el almacenamiento del pago. |
| Idempotencia | `tests/test_idempotencia.py` | Evitar reservas y pagos duplicados. |
| Validación de pagos | `tests/test_idempotencia.py` | Rechazar importes incorrectos sin modificar los cupos. |
| Recuperación HTTP 401 | `tests/test_http_401.py` | Comprobar renovación controlada y bloqueo de envíos no autorizados mediante respuestas HTTP de prueba. |

Las pruebas automatizadas utilizan instalaciones temporales y datos ficticios.

Para ejecutar el conjunto de pruebas:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Los resultados deben verificarse nuevamente después de integrar cambios en las clases de dominio o los servicios.

## 2.6 Trazabilidad con las issues

| Issue | Relación con el diagrama |
|---|---|
| [#8](../../../../issues/8) | Diagrama de clases UML, relaciones, multiplicidades, composición y alcance |
| [#19](../../../../issues/19) | Registro seguro de clientes, validación de RUT y protección de datos |
| [#20](../../../../issues/20) | Reservas, pagos, control de cupos y transacciones |
| [#26](../../../../issues/26) | Sincronización con Supabase, comunicación segura y recuperación |
| [#27](../../../../issues/27) | Generación de datos de ejemplo utilizando los repositorios |
| [#28](../../../../issues/28) | Abstracción, herencia, polimorfismo y concordancia entre UML y código |

## 2.7 Control de las observaciones del docente

| Observación | Corrección realizada | Estado |
|---|---|---|
| Persona sin método abstracto | Incorporación de `tipo()` como método abstracto | Corregido |
| Falta de polimorfismo | Implementación de `tipo()` en Usuario y Cliente; Guia contemplada en el diseño | Parcialmente implementado |
| Falta de composición | Incorporación de las composiciones Reserva–Pago y Cancelacion–Devolucion | Corregido en el UML |
| Alcance sin definir | Identificación de clases implementadas y pendientes | Actualizado; falta acuerdo final del equipo |
| Diferencias entre el UML y el código | Actualización de atributos, métodos, clases y relaciones existentes | Actualizado según la implementación revisada |
| Herencia no implementada | Incorporación de Persona y sus subclases Usuario y Cliente | Implementado en el código |
| Pruebas de regresión | Incorporación de pruebas de POO y conservación del comportamiento existente | Pendiente de verificación final |

El diagrama debe mantenerse actualizado durante el desarrollo para reflejar las clases y relaciones realmente implementadas.

Las funcionalidades pendientes se conservan identificadas como parte del diseño previsto y no se presentan como funcionalidades terminadas.
