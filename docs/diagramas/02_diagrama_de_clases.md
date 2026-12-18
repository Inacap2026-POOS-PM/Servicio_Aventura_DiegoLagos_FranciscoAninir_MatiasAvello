# 02 · Diagrama de clases

La actualización del 17/12/2026 amplía el código de [`5f6dc7a`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/5f6dc7ab4a6f382b09522b81682d8f4f78d8ae21). La validación de estos cambios sigue pendiente. Francisco registró la revisión del diagrama el 16/12 en [`693d113`](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/commit/693d113). Las pruebas se detallan en el [README](../../README.md#pruebas-del-sistema).

El diagrama distingue el **dominio**, los **servicios e infraestructura** y la **jerarquía de excepciones**. Representa las clases relevantes y sus relaciones, diferenciando el código implementado del diseño pendiente.

```text
presentacion/ → aplicacion/ → dominio/
                     ↓
              infraestructura/ → sqlite/
                     ↓
              Supabase (API REST sobre HTTPS)
```

Visibilidad: `+` público · `-` privado por convención · `#` protegido por convención. `<<abstract>>` identifica una clase abstracta, `<<enumeration>>` una enumeración y `<<pendiente>>` una clase no implementada. Un asterisco al final del método indica abstracción. Los atributos públicos de las entidades Python se representan tal como existen; las entidades congeladas restringen su modificación ordinaria.

## 2.1 Dominio (`dominio/`)

El contrato `Persona.tipo()` permite mostrar etiquetas de usuario, cliente y guía. Las autorizaciones dependen del rol y de la sesión. Para publicar una salida, el catálogo comprueba la agenda en la transacción de escritura.

Paquete describe un recorrido; Salida establece fechas, guía, precio y capacidad. Las relaciones del modelo de negocio se materializan en parte mediante identificadores y claves foráneas, no necesariamente mediante referencias directas entre objetos.

```mermaid
classDiagram
    direction TB
    class Persona {
        <<abstract>>
        +tipo() str*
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
        +id_cliente: int opcional
        +tipo() str
        +normalizado() Cliente
    }
    class Guia {
        +nombre: str
        +telefono: str
        +correo: str
        +dias_habilitados: tuple
        +id_guia: int opcional
        +tipo() str
        +normalizado() Guia
        +esta_libre(inicio, fin, ocupaciones) bool
    }
    class Destino {
        +nombre: str
        +descripcion: str
        +ubicacion: str
        +entrada_clp: int
        +disponible: bool
        +id_destino: int opcional
        +normalizado() Destino
    }
    class Paquete {
        +nombre: str
        +descripcion: str
        +destinos: tuple~Destino~
        +activo: bool
        +id_paquete: int opcional
        +agregar_destino(destino) Paquete
        +calcular_entradas() int
        +normalizado() Paquete
        +exigir_destinos_disponibles() None
    }
    class Salida {
        +inicio: date
        +termino: date
        +lugar: str
        +cupo_maximo: int
        +gasto_var_clp: int
        +gasto_fijo_clp: int
        +pax_previstos: int
        +margen_pct: float
        +entradas_clp: int
        +estado: str
        +id_salida: int opcional
        +normalizado(hoy) Salida
        +calcular_precio() int
    }
    class SalidaCatalogo {
        +id_salida: int
        +paquete: str
        +destinos: tuple~Destino~
        +inicio: date
        +termino: date
        +lugar: str
        +precio_clp: int
        +entradas_clp: int
        +cupo_maximo: int
        +cupos_vendidos: int
        +estado: str
        +paquete_activo: bool
        +cupos_disponibles() int
        +estado_actual(hoy) str
        +se_puede_vender(hoy) bool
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
        +movilizacion: bool opcional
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
        +cantidad: int
        +motivo: str
        +validar(activos)
        +es_total(activos)
    }
    class Devolucion {
        +monto_clp: int
        +medio: str
        +cupos_activos: int
    }

    Persona <|-- Usuario
    Persona <|-- Cliente
    Persona <|-- Guia
    Usuario --> Rol : tiene
    SalidaCatalogo "0..*" o-- "1..*" Destino : muestra recorrido
    SalidaCatalogo ..> Salida : consulta de venta
    Paquete "0..*" o-- "1..*" Destino : incluye
    Paquete "1" --> "0..*" Salida : se programa en
    Guia "1" --> "0..*" Salida : guia
    Salida "1" --> "0..*" Reserva : recibe
    Cliente "1" --> "0..*" Reserva : compra
    Usuario "1" --> "0..*" Reserva : vende
    Cotizacion ..> Salida : representa disponibilidad
    SolicitudReserva --> "1" Pago : incluye datos
    SolicitudReserva ..> Reserva : origina
    Reserva "1" *-- "1" Pago : se paga con
    Reserva "1" --> "0..*" Cancelacion : puede tener
    Usuario "1" --> "0..*" Cancelacion : solicita
    Usuario "0..1" --> "0..*" Cancelacion : resuelve
    Cancelacion "1" *-- "0..1" Devolucion : origina
    Pago "1" --> "0..*" Devolucion : se devuelve por

    note for Persona "ABC y abstractmethod"
    note for Usuario "Cuenta autenticada sin hash ni datos de contacto"
    note for Guia "Contacto validado; dias habilitados y solapamiento"
    note for Cotizacion "total_clp es una propiedad calculada"
    note for Reserva "total_clp es una propiedad calculada"
    note for SolicitudReserva "Codigo unico; movilizacion opcional"
```

### Relaciones principales

| Relación | Tipo y multiplicidad | Uso |
|---|---|---|
| Persona – Usuario / Cliente / Guia | Generalización | Las tres clases implementan el contrato abstracto `tipo()`. |
| Usuario – Rol | Asociación | Cada usuario posee un rol. |
| Paquete – Destino | Agregación · muchos a muchos | Un paquete publicado incluye uno o más destinos; un destino puede reutilizarse. |
| Paquete – Salida | Asociación · 1 a 0..* | Un paquete se programa en múltiples fechas. |
| Guia – Salida | Asociación · 1 a 0..* | Una salida requiere un guía; sus asignaciones no deben solaparse. |
| Salida / Cliente / Usuario – Reserva | Asociaciones · 1 a 0..* | Una reserva identifica salida, cliente y vendedor. |
| Reserva – Pago | Composición · 1 a 1 | Una reserva confirmada tiene un pago completo registrado. |
| Reserva – Cancelacion | Asociación · 1 a 0..* | Una reserva puede tener varias cancelaciones. |
| Usuario – Cancelacion | Asociaciones de solicitante y resolutor | La solicitud requiere un usuario; el resolutor es opcional mientras esté pendiente. |
| Cancelacion – Devolucion | Composición · 1 a 0..1 | Una cancelación aprobada puede originar una devolución. |
| Pago – Devolucion | Asociación · 1 a 0..* | Cada devolución se vincula al pago original. |

### Justificación de las composiciones

**Reserva – Pago:** la composición solicitada por el docente expresa la dependencia del registro persistente de pago respecto de la reserva confirmada. El servicio local escribe reserva, pago y evento en la misma transacción; el remoto confirma mediante PostgreSQL. El objeto Python `Pago` de `SolicitudReserva` contiene los datos previos a persistir y puede existir antes de la confirmación. La relación conceptual no implica eliminación en cascada de datos históricos.

**Cancelacion – Devolucion:** la devolución depende de la cancelación que la origina. La multiplicidad `0..1` admite cancelaciones pendientes o rechazadas sin devolución. El servicio local crea la devolución en la misma transacción de aprobación.

### Alcance de las clases de dominio

| Clase | Archivo | Estado |
|---|---|---|
| Persona | `dominio/persona.py` | Implementada |
| Usuario, Rol, DatosCuenta | `dominio/usuario.py` | Implementadas |
| Cliente | `dominio/cliente.py` | Implementada |
| Guia | `dominio/guia.py` | Registro y listado autorizados, datos protegidos y agenda |
| Destino | `dominio/destino.py` | Implementada. Campos públicos y normalización |
| Paquete | `dominio/paquete.py` | Implementada. `destinos` es `tuple[Destino, ...]`. Agregar devuelve un nuevo paquete |
| Salida | `dominio/salida.py` | Valida y calcula el precio. La FK del guía y el precio calculado se guardan en la tabla |
| SalidaCatalogo | `dominio/salida.py` | Proyección de lectura que distingue las tarifas actuales de los destinos y el total de entradas guardado en la salida. Conserva su precio publicado y calcula la disponibilidad |
| Cotizacion, SolicitudReserva, Reserva | `dominio/reserva.py` | Implementadas |
| Pago | `dominio/pago.py` | Implementada |
| Cancelacion | `dominio/cancelacion.py` | Implementada en modo local |
| Devolucion | `dominio/devolucion.py` | Implementada en modo local |

La gestión de cancelaciones opera sobre SQLite local. Las instalaciones vinculadas requieren una operación remota equivalente antes de habilitar esa escritura.

`Cliente.id_cliente` y `Guia.id_guia` admiten `None` antes del registro; `SolicitudReserva.movilizacion` admite `bool` o `None`. `Cotizacion.total_clp` y `Reserva.total_clp` son propiedades calculadas.

### Disponibilidad de Guia (RF09, RF10 y RN07)

`normalizado()` valida el contacto, el identificador opcional y entre uno y siete días semanales sin duplicados. `esta_libre(inicio, fin, ocupaciones)` valida fechas de tipo `date`, descarta solapamientos inclusivos (`inicio <= ocupado_fin` y `fin >= ocupado_inicio`) y verifica los días habilitados. Para comprobar la semana revisa un máximo de siete días; la revisión de ocupaciones depende de la cantidad de intervalos recibidos.

El alta desde el menú y el script comparten `ServicioCatalogo.registrar_guia()`. La disponibilidad se guarda en JSON. `_exigir_guia_libre()` consulta `agenda_guia()` y llama a `Guia.esta_libre()` antes de insertar una salida. La comprobación no requiere descifrar el teléfono.

## 2.2 Servicios e infraestructura (`aplicacion/`, `infraestructura/`, `sqlite/`)

Los servicios verifican autorización y coordinan reglas de negocio. Los repositorios concentran consultas parametrizadas. Se diferencian la confirmación local y la confirmación remota: en modo local SQLite escribe reserva, pago y evento juntos; en modo vinculado la solicitud queda cifrada y pendiente hasta que Supabase la confirma. Existe una instalación local autorizada por proyecto remoto.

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
        +mi_perfil() tuple
        +cambiar_clave(actual, nueva, confirmacion) None
        -_autorizar(con) None
        -_proteger(datos) tuple
    }
    class ServicioClientes {
        +acceso: ServicioAcceso
        +base: ConexionSQL
        +seguridad: Seguridad
        +repo: RepositorioClientes
        +registrar(cliente) int
        +buscar_por_rut(rut) Cliente opcional
        +actualizar_contacto(rut, telefono, correo) Cliente
        -_autorizar(con) None
    }
    class ServicioCatalogo {
        -_autorizar(con)
        +registrar_guia(guia, conexion) int
        +listar_guias() list~Guia~
        +registrar_destino(destino) int
        +obtener_destino(identificador) Destino
        +modificar_destino(identificador, destino) None
        +listar_destinos(solo_disponibles) list~Destino~
        +retirar_destino(identificador) None
        +eliminar_destino(identificador) None
        +crear_paquete(nombre, descripcion, ids_destinos) int
        +modificar_paquete(id_paquete, nombre, descripcion, ids_destinos) None
        +retirar_paquete(id_paquete) None
        +eliminar_paquete(id_paquete) None
        +obtener_paquete(id_paquete) Paquete
        -_exigir_guia_libre(con, id_guia, inicio, termino)
        +programar_salida(id_paquete, id_guia, salida) int
        +reutilizar_salida(id_salida, inicio, termino, id_guia) int
        -_publicar(con, id_paquete, id_guia, salida)
        +listar_salidas_vigentes(desde, hasta, cupos, destino, precio_max) list~SalidaCatalogo~
        +historial_salidas() list~SalidaCatalogo~
        +listar_paquetes() list~Paquete~
        +filtrar_salidas(desde, hasta, cupos) list~SalidaCatalogo~
    }
    class ServicioReservas {
        -_autorizar(con)
        +cotizar(id_salida, cantidad)
        +confirmar(solicitud) Reserva
        +buscar(valor, vendedor, paquete)
        +comprobante(codigo) str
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
        -_autorizar(con, administrador)
        +corregir_observaciones(codigo, texto)
        +cancelar(codigo, cantidad, motivo)
        +pendientes()
        +resolver(codigo, identificador, aprobar)
    }
    class ServicioReportes {
        +por_periodo(desde, hasta)
        +por_vendedor(desde, hasta) list
        +mis_ventas(desde, hasta) list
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
        +listar_destinos(con, solo_disponibles)$
        +actualizar_destino(con, identificador, datos)$
        +retirar_destino(con, identificador)$
        +destino_utilizado(con, identificador)$
        +destinos_de_paquete(con, id_paquete)$
        +actualizar_paquete(con, id_paquete, nombre, descripcion)$
        +retirar_paquete(con, id_paquete)$
        +paquete_con_salidas(con, id_paquete)$
        +borrar_recorrido(con, id_paquete)$
        +eliminar_paquete(con, id_paquete)$
        +listar_guias(con)$
        +agenda_guia(con, id_guia)$
        +listar_salidas(con)$
        +tiene_vinculo_remoto(con)$
        +eliminar_destino(con, identificador)$
        +ids_paquetes(con)$
    }
    class RepositorioReservas {
        +reservas: RepositorioBase
        +pagos: RepositorioBase
        +operaciones: RepositorioBase
        +salida(con, identificador)$
        +cliente_existe(con, identificador)$
        +cupos_vendidos(con, id_salida)$
        +por_codigo(con, codigo)$
        +historial(con, codigo, indice, vendedor, paquete)$
    }
    class RepositorioCancelaciones {
        +cancelaciones: RepositorioBase
        +devoluciones: RepositorioBase
        +detalle(con, codigo)$
        +pendientes(con)$
        +resolver(con, identificador, estado, usuario)$
        +marcar_cancelada(con, identificador)$
        +corregir(con, identificador, vendedor, texto)$
    }
    class RepositorioReportes {
        +por_periodo(con, desde, hasta)$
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
        +vincular(correo, clave)
        +sincronizar(forzar) bool
        +iniciar() None
        +detener() None
        -_guardar_tokens(datos)
        -_acceso_remoto(cfg) str
        -_huella_catalogo(catalogo)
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
    ServicioAcceso --> ConexionSQL
    ServicioAcceso ..> RepositorioUsuarios
    ServicioAcceso ..> Seguridad
    ServicioUsuarios --> ServicioAcceso
    ServicioUsuarios --> RepositorioUsuarios
    ServicioUsuarios --> Seguridad
    ServicioClientes --> ServicioAcceso
    ServicioClientes --> RepositorioClientes
    ServicioClientes --> Seguridad
    ServicioCatalogo --> RepositorioCatalogo
    ServicioCatalogo --> ServicioAcceso
    ServicioCatalogo --> Seguridad
    ServicioCatalogo ..> RepositorioReservas : cupos vendidos
    ServicioReservas --> ServicioAcceso
    ServicioReservas --> RepositorioReservas
    ServicioReservas --> Seguridad
    ServicioReservasRemotas --> SincronizadorSupabase
    ServicioReservasRemotas ..> ResultadoSolicitud
    ServicioCancelaciones --> ServicioAcceso
    ServicioCancelaciones --> Seguridad
    ServicioReportes --> ServicioAcceso
    ServicioCancelaciones ..> RepositorioCancelaciones
    ServicioReportes ..> RepositorioReportes
    RepositorioBase <|-- RepositorioClientes
    RepositorioCatalogo --> "5" RepositorioBase : reutiliza
    RepositorioReservas --> "3" RepositorioBase : reutiliza
    RepositorioCancelaciones --> "2" RepositorioBase : reutiliza
    RepositorioBase ..> ConexionSQL : recibe conexion
    RepositorioUsuarios ..> ConexionSQL : recibe conexion
    SincronizadorSupabase --> ConexionSQL
    SincronizadorSupabase --> Seguridad
    SincronizadorSupabase --> RepositorioSincronizacion
    SincronizadorSupabase --> ConexionSupabase
    SincronizadorSupabase ..> RepositorioReservas
    RepositorioSincronizacion --> ConexionSQL

    note for Seguridad "bcrypt, Fernet e indices HMAC-SHA256"
    note for ConexionSQL "BEGIN IMMEDIATE en escrituras; commit o rollback"
    note for ServicioReservas "Revalida cupos; reserva, pago y evento en una transaccion"
    note for ServicioReservasRemotas "Solicitud pendiente; Supabase confirma"
    note for SincronizadorSupabase "Huella SHA-256, recuperacion 401 y exclusion mutua"
    note for ConexionSupabase "REST sobre HTTPS; configuracion externa"
```

### Archivos y clases correspondientes

| Archivo | Clase |
|---|---|
| `aplicacion/servicio_acceso.py` | ServicioAcceso |
| `aplicacion/servicio_usuarios.py` | ServicioUsuarios |
| `aplicacion/servicio_clientes.py` | ServicioClientes |
| `aplicacion/servicio_reservas.py` | ServicioReservas |
| `aplicacion/servicio_reservas_remotas.py` | ServicioReservasRemotas, ResultadoSolicitud |
| `aplicacion/servicio_catalogo.py` | ServicioCatalogo |
| `aplicacion/servicio_cancelaciones.py` | ServicioCancelaciones |
| `aplicacion/servicio_reportes.py` | ServicioReportes |
| `infraestructura/seguridad.py` | Seguridad |
| `infraestructura/repositorio_base.py` | RepositorioBase |
| `infraestructura/repositorio_usuarios.py` | RepositorioUsuarios |
| `infraestructura/repositorio_clientes.py` | RepositorioClientes |
| `infraestructura/repositorio_catalogo.py` | RepositorioCatalogo |
| `infraestructura/repositorio_reservas.py` | RepositorioReservas |
| `infraestructura/repositorio_cancelaciones.py` | RepositorioCancelaciones |
| `infraestructura/repositorio_reportes.py` | RepositorioReportes |
| `infraestructura/repositorio_sincronizacion.py` | RepositorioSincronizacion |
| `infraestructura/sincronizador_supabase.py` | SincronizadorSupabase |
| `infraestructura/conexion_supabase.py` | ConexionSupabase |
| `sqlite/conexion_sql.py` | ConexionSQL |

RepositorioBase es concreto, no abstracto. RepositorioClientes hereda de él; RepositorioCatalogo, RepositorioReservas y RepositorioCancelaciones reutilizan instancias de clase de RepositorioBase. RepositorioUsuarios implementa consultas específicas. Las multiplicidades 5, 3 y 2 representan los objetos de repositorio reutilizados, no propiedad exclusiva por cada instancia.

### Manejo de excepciones

```mermaid
classDiagram
    direction TB
    class Exception
    class FormularioCancelado
    Exception <|-- FormularioCancelado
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

Las excepciones específicas separan errores de validación, autorización, disponibilidad, almacenamiento y comunicación. La presentación muestra mensajes comprensibles sin revelar detalles técnicos sensibles.

### Capa de presentación: ventana gráfica (H13)

En `aplicacion/arranque.py`, `cargar_ventana()` comprueba si la interfaz gráfica está disponible. `python main.py` intenta abrirla y recurre a la consola si faltan componentes gráficos o una pantalla. `--consola` inicia directamente la consola y `--ventana` exige la ventana. La configuración inicial y la vinculación con Supabase siguen en consola.

La ventana permite gestionar cuentas, destinos, guías, paquetes y salidas según el rol. El vendedor registra clientes, filtra salidas, confirma ventas y consulta el historial. En modo local puede corregir observaciones y cancelar cupos. Administración resuelve las solicitudes pendientes (todas las cancelaciones totales y las parciales pedidas con menos de 48 horas de anticipación) y consulta los reportes y la actividad de los vendedores. El vendedor además actualiza el contacto de sus clientes, guarda comprobantes en TXT y consulta sus ventas. Cada usuario cambia su contraseña en «Mi perfil». En modo vinculado el vendedor consulta sus solicitudes. Solo la respuesta de Supabase confirma la venta. Cada vista invoca los servicios de aplicación, que comprueban permisos aunque se intente acceder a una operación fuera del menú del rol.

```mermaid
classDiagram
    direction LR
    class VentanaPrincipal {
        +acceso: ServicioAcceso
        +local: bool
        +mostrar_inicio(aviso)
        +mostrar_menu(usuario)
        +abrir(nombre) Vista
        +revisar_sesion() bool
    }
    class InicioSesion {
        +entrar()
    }
    class Vista {
        +ejecutar(accion) tuple
        +cargar(consulta, fila) Vista
        +mostrar(filas)
        +seleccion() tuple
        +avisar(texto)
    }
    class VistaCuentas {
        +crear()
        +editar()
        +guardar()
        +desactivar()
        +refrescar()
    }
    class VistaCancelaciones {
        +resolver(aprobar)
        +refrescar()
    }
    class VistaReportes {
        +consultar()
    }
    class VistaBuscarReserva {
        +buscar()
        -_actual()
        -_detalle()
        -_comprobante()
        -_editar()
        -_cancelar()
    }
    class VistaClientes {
        +buscar()
        -_contacto()
    }
    class VistaMisVentas {
        +consultar()
    }
    class VistaActividadVendedores {
        +consultar()
    }
    class VistaPerfil {
        +guardar()
    }
    VentanaPrincipal *-- InicioSesion
    VentanaPrincipal *-- Vista
    Vista <|-- VistaCuentas
    Vista <|-- VistaCancelaciones
    Vista <|-- VistaReportes
    Vista <|-- VistaBuscarReserva
    Vista <|-- VistaClientes
    Vista <|-- VistaMisVentas
    Vista <|-- VistaActividadVendedores
    VentanaPrincipal *-- VistaPerfil
    InicioSesion ..> ServicioAcceso
    VistaCuentas ..> ServicioUsuarios
    VistaCancelaciones ..> ServicioCancelaciones
    VistaReportes ..> ServicioReportes
    VistaBuscarReserva ..> ServicioReservas
    VistaBuscarReserva ..> ServicioCancelaciones
    VistaClientes ..> ServicioClientes
    VistaMisVentas ..> ServicioReportes
    VistaActividadVendedores ..> ServicioReportes
    VistaPerfil ..> ServicioUsuarios
```

| Archivo | Contenido |
|---|---|
| `presentacion/ventana_principal.py` | `VentanaPrincipal` (inicio con un mosaico por sección, barra superior y vuelta al inicio con Esc), la función `secciones(usuario, local)` que decide el menú de cada rol y `ejecutar()`, con la misma firma que la consola |
| `presentacion/tema.py` | Diseño negro con naranjo: `aplicar_tema()` define los colores de todos los controles de customtkinter y `elegir_fuente()` la letra. No contiene reglas |
| `presentacion/inicio_sesion.py` | `InicioSesion` |
| `presentacion/vista_perfil.py` | `VistaPerfil`: datos propios y cambio de contraseña (RF30) |
| `presentacion/componentes.py` | `Vista`: título, tabla, aviso y `ejecutar()`, que muestra el texto de `ErrorAgencia` y nunca la traza |
| `presentacion/vista_superadministrador.py` | `VistaCuentas` |
| `presentacion/vista_administrador.py` | `VistaCancelaciones`, `VistaReportes`, `VistaActividadVendedores` y las funciones `vista_destinos()`, `vista_guias()`, `vista_paquetes()` y `vista_salidas()`, que habilitan la gestión del catálogo mediante servicios |
| `presentacion/vista_agente.py` | `VistaBuscarReserva` (con comprobante), `VistaClientes`, `VistaMisVentas`, `vista_salidas_disponibles()`, `_cliente()`, `_reservar()` y `_solicitudes()`. El historial permite filtrar por vendedor y paquete. El vendedor utiliza `ServicioClientes` y `ServicioReservas` o `ServicioReservasRemotas` según el modo |
| `presentacion/formularios_ventana.py` | `formulario()`, `boton()`, `entero()`, `filtros()`, `operar_seleccion()`, `ver_texto()`, `barra_periodo()` y `periodo()` |
| `presentacion/mensajes.py` | `clp()` da formato a los importes y `mensaje_error()` traduce errores de aplicación |

`RepositorioBase.obtener(self, con, *valores)` admite una o varias partes de la clave. La firma del diagrama abrevia el último parámetro como `valores`.

Las excepciones comunes están en `dominio/errores.py`. `FormularioCancelado` pertenece a `presentacion/validaciones_formulario.py`, `ClienteYaRegistrado` a `aplicacion/servicio_clientes.py`, `PagoIncompleto` a `dominio/pago.py` y `SinCupos`, `SalidaNoDisponible` y `PrecioActualizado` a `dominio/reserva.py`.

`SalidaCatalogo.se_puede_vender()` filtra el recorrido. `ServicioReservas._cotizar()` repite la verificación con `RepositorioReservas.salida()`. En modo vinculado `av_confirmar_reserva` decide con los datos recibidos en Supabase.

## 2.3 Cómo se aplican los cuatro pilares de la POO

### Abstracción

Persona utiliza `ABC` y `abstractmethod` para declarar el contrato que deben implementar sus subclases. Instanciarla directamente genera `TypeError`.

```python
from abc import ABC, abstractmethod

class Persona(ABC):
    @abstractmethod
    def tipo(self) -> str:
        raise NotImplementedError
```

### Herencia

Usuario, Cliente y Guia heredan de Persona. ServicioReservasRemotas hereda de ServicioReservas para reutilizar la autorización y cotización; RepositorioClientes hereda de RepositorioBase. En la ventana gráfica, VistaCuentas, VistaCancelaciones, VistaReportes y VistaBuscarReserva heredan de Vista, que reúne la tabla y el manejo de errores. No se atribuye herencia a las clases que solamente reutilizan objetos.

### Encapsulamiento

Seguridad mantiene las operaciones criptográficas; ServicioAcceso administra sesiones; los repositorios encapsulan las consultas. `dataclass(frozen=True)` restringe la modificación ordinaria de entidades y `repr=False` evita la representación automática de los datos personales de Cliente, DatosCuenta y Guia. Los atributos con guion bajo son internos por convención de Python, no un mecanismo de seguridad. La autorización y el cifrado siguen siendo necesarios.

### Polimorfismo

En `presentacion/mensajes.py`, `etiqueta_persona(persona)` invoca `persona.tipo()`. La consola usa la misma función para identificar al usuario autenticado y confirmar el alta de clientes y guías. `FormularioCancelado` representa una salida voluntaria del formulario, separada de los errores de negocio.

## 2.4 Integridad y seguridad de las operaciones

### Confirmación local de reservas

El servicio verifica sesión y rol, valida la solicitud, comprueba su código de operación, existencia del cliente, precio y cupos, y registra conjuntamente reserva, pago completo y evento. `BEGIN IMMEDIATE` adquiere el bloqueo de escritura antes de revalidar cupos. Un fallo revierte la transacción. Una repetición con los mismos datos recupera el resultado anterior; con datos distintos se rechaza.

### Confirmación remota de reservas

En modo vinculado, SQLite almacena la solicitud cifrada, el sincronizador envía el catálogo cuando corresponde y utiliza funciones RPC. PostgreSQL revalida permisos, precio y disponibilidad y registra la reserva y el pago si proceden. El resultado confirmado se incorpora a SQLite. Una solicitud pendiente no equivale a una reserva confirmada. Ante HTTP 401 se programa renovación controlada; el rechazo persistente requiere volver a vincular.

Al recibir de nuevo una confirmación, SQLite mantiene una reserva y un pago. En Supabase, el [reintento de la función remota](../evidencias/README.md#reintento-sin-duplicados) con el mismo identificador y contenido devolvió la misma respuesta y conservó los totales. Quedan pendientes el reenvío HTTP completo tras perder una respuesta y la prueba de dos confirmaciones concurrentes por el último cupo en Supabase.

## 2.5 Pruebas relacionadas con el diagrama

| Prueba | Archivo | Objetivo |
|---|---|---|
| Abstracción | `tests/test_persona.py` | Persona no puede instanciarse. |
| Herencia y polimorfismo | `tests/test_persona.py` | Usuario, Cliente y Guia cumplen Persona y devuelven resultados distintos; se conservan permisos y normalización. |
| Validación de Guia | `tests/test_persona.py` | Normalizar contacto y días, rechazar valores inválidos, evitar la representación automática de datos personales. |
| Disponibilidad de Guia | `tests/test_persona.py` | Días habilitados, fechas inválidas y solapamientos inclusivos. |
| Concurrencia | `tests/test_concurrencia.py` | Aceptar una sola de dos confirmaciones simultáneas del último cupo en SQLite. |
| Rollback | `tests/test_rollback.py` | Revertir escrituras ante fallo en el pago. |
| Idempotencia y validación de pagos | `tests/test_idempotencia.py` | Evitar duplicación y rechazar importes incorrectos. |
| Solicitudes pendientes | [test_solicitudes.py](../../tests/test_solicitudes.py) | Verificar almacenamiento cifrado, estados sin venta y aplicación de una misma confirmación sin duplicar pagos. |
| HTTP 401 | `tests/test_http_401.py` | Renovación controlada y bloqueo de envíos no autorizados mediante respuestas HTTP controladas. |

La [tabla de aceptación](../../README.md#aceptación-por-criterio) separa los resultados de la versión anterior y los casos pendientes. Para ejecutar las pruebas desde la raíz se usa el siguiente comando.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Las pruebas de `test_guias.py` cubren cifrado, permisos, menú e idempotencia de ejemplos. `test_paquetes_salidas.py` comprueba solapamientos y días no habilitados.

## 2.6 Trazabilidad con las issues

| Issue | Relación con el diagrama |
|---|---|
| [#8](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/8) | Diagrama UML, composición, multiplicidades y alcance |
| [#14](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/14) | Guia, disponibilidad semanal y asignación sin solapamientos |
| [#19](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/19) | Registro seguro de clientes |
| [#20](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/20) | Reservas, pagos y transacciones |
| [#26](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/26) | Sincronización y recuperación |
| [#27](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/27) | Generador de datos con repositorios y Guia |
| [#28](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/28) | Abstracción, herencia, polimorfismo y concordancia UML |

## 2.7 Control de observaciones del docente

| Observación | Corrección | Estado |
|---|---|---|
| Persona sin método abstracto | `tipo()` abstracto | Corregido |
| Falta de polimorfismo | Usuario, Cliente y Guia implementan `tipo()` | Implementado en código y UML |
| Falta de composición | Reserva–Pago y Cancelacion–Devolucion | Corregido en el modelo de negocio |
| Alcance | Dominio, servicios, infraestructura y presentación | Atención por ventana o consola. La ampliación de RF25 espera validación en escritorio. |
| Diferencias UML y código | Clases, atributos, métodos y relaciones actualizados | Francisco registró la revisión del 16/12 en [#8](https://github.com/Inacap2026-POOS-PM/Servicio_Aventura_DiegoLagos_FranciscoAninir_MatiasAvello/issues/8#issuecomment-7785225566). Las propiedades calculadas, como `total_clp`, se representan como atributos. |
| Herencia no implementada | Las tres clases heredan de Persona | Implementada |
| Regresión | Pruebas de servicios, menú y POO | Ver README |
| Agenda del guía | Consulta dentro de la transacción de publicación | Implementada |

El diagrama debe revisarse cuando cambien las clases o sus responsabilidades. [Referencia de notación de Mermaid](https://mermaid.js.org/syntax/classDiagram.html).
