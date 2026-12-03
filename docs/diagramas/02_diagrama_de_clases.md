# 02 · Diagrama de clases

Está dividido en dos partes: **dominio** (las clases del negocio) y **servicios e infraestructura** (cómo se guardan los datos y cómo se protege el acceso). Las pantallas usan los servicios de aplicación y las reglas del dominio, y los repositorios concentran las lecturas y escrituras.

```
presentacion/  →  aplicacion/  →  dominio/
                      ↓
               infraestructura/  →  sqlite/ (base local)  ⇄  Supabase (copia sincronizada)
```

Visibilidad: `-` privado · `#` protegido · `+` público

## 2.1 Dominio (`dominio/`)

El **paquete** describe el recorrido (qué destinos se visitan). La **salida** fija cuándo se ofrece, a qué precio y con qué capacidad. Cada reserva corresponde a una salida y a un cliente.

```mermaid
classDiagram
    direction TB

    class Persona {
        <<abstract>>
        #nombre: str
        #telefono: str
        #correo: str
        +validar_contacto() bool
    }

    class Usuario {
        -nombre_usuario: str
        -rol: str
        -activo: bool
        -hash_clave: str
        -fallos: int
        -bloqueo_hasta: datetime
        +verificar_contrasena(clave) bool
        +tiene_permiso(accion) bool
    }

    class Cliente {
        -apellido: str
        -rut: str
        +validar_rut() bool
    }

    class Guia {
        -dias_habilitados: list
        +esta_libre(inicio, fin) bool
    }

    class Destino {
        -nombre: str
        -descripcion: str
        -ubicacion: str
        -entrada_clp: int
        -disponible: bool
        +validar() bool
    }

    class Paquete {
        -nombre: str
        -descripcion: str
        -destinos: list~Destino~
        -activo: bool
        +agregar_destino(destino) None
        +calcular_entradas() int
    }

    class Salida {
        -inicio: date
        -termino: date
        -lugar: str
        -cupo_maximo: int
        -gasto_var_clp: int
        -gasto_fijo_clp: int
        -pax_previstos: int
        -margen_pct: float
        -precio_clp: int
        -estado: str
        +calcular_precio() int
        +cupos_disponibles() int
    }

    class Reserva {
        -codigo: str
        -cantidad_inicial: int
        -precio_unit_clp: int
        -fecha: datetime
        -estado: str
        -observaciones: str
        -movilizacion: bool
        +cupos_activos() int
        +validar_cantidad(disponibles) bool
    }

    class Pago {
        -monto_clp: int
        -medio: str
        -fecha: datetime
        +validar_importe() bool
    }

    class Cancelacion {
        -tipo: str
        -cantidad: int
        -motivo: str
        -estado: str
        -fecha: datetime
        +aprobar(decisor) None
        +rechazar(decisor, motivo) None
    }

    class Devolucion {
        -monto_clp: int
        -fecha: datetime
        +calcular_importe() int
    }

    Persona <|-- Usuario
    Persona <|-- Cliente
    Persona <|-- Guia

    Paquete "0..*" o-- "1..*" Destino : incluye
    Paquete "1" --> "0..*" Salida : se programa en
    Guia "1" --> "0..*" Salida : guía
    Salida "1" --> "0..*" Reserva : recibe
    Cliente "1" --> "0..*" Reserva : compra
    Usuario "1" --> "0..*" Reserva : vende
    Reserva "1" --> "1" Pago : se paga con
    Reserva "1" --> "0..*" Cancelacion : puede tener
    Usuario "1" --> "0..*" Cancelacion : solicita / resuelve
    Cancelacion "1" --> "0..1" Devolucion : origina
    Pago "1" --> "0..*" Devolucion : se devuelve por
```

### Relaciones principales

| Relación | Tipo y multiplicidad | Uso en el sistema |
|---|---|---|
| Paquete – Destino | Agregación · muchos a muchos | Un paquete publicado combina al menos un destino. Un destino puede figurar en varios paquetes. |
| Paquete – Salida | Asociación · 1 a 0..* | Un recorrido se programa varias veces. Cada salida conserva fechas, cupos y precio propios. |
| Guia – Salida | Asociación · 1 a 0..* | Cada salida requiere un guía disponible. Sus fechas no se pueden cruzar con otra asignación. |
| Salida / Cliente / Usuario – Reserva | Asociaciones · 1 a 0..* | Cada reserva identifica la salida, el cliente y el vendedor original. |
| Reserva – Pago | Asociación · 1 a 1 | Cada reserva confirmada tiene un pago completo. |
| Reserva – Cancelacion – Devolucion | Asociaciones · 1 a 0..* y 1 a 0..1 | Una reserva puede tener varias cancelaciones. Cada cancelación aprobada origina una devolución vinculada al pago original. |

## 2.2 Servicios e infraestructura (`aplicacion/`, `infraestructura/`, `sqlite/`)

Siguiendo la decisión del informe, hay **una sola base SQLite local autorizada para escribir**. Supabase guarda la copia sincronizada. Cada venta guarda en la misma transacción la reserva, el pago y la operación pendiente, que se envía después a Supabase con un identificador único.

```mermaid
classDiagram
    direction TB

    class ServicioAcceso {
        +iniciar_sesion(usuario, clave) Usuario
        +cerrar_sesion() None
    }
    class ServicioUsuarios {
        +crear_superadministrador(datos) int
        +crear_usuario(datos, rol) int
        +desactivar(id) None
    }
    class ServicioCatalogo {
        +gestionar_destino(datos) int
        +gestionar_guia(datos) int
        +crear_paquete(datos) int
        +programar_salida(datos) int
        +listar_salidas_vigentes() list
    }
    class ServicioClientes {
        +registrar(datos) int
        +buscar_por_rut(rut) Cliente
    }
    class ServicioReservas {
        +confirmar(salida, cliente, cantidad, medio) Reserva
        +modificar(reserva, datos) None
        +buscar(codigo_o_rut) list
    }
    class ServicioCancelaciones {
        +cancelar_parcial(reserva, cantidad, motivo) Cancelacion
        +solicitar_total(reserva, motivo) Cancelacion
        +resolver(cancelacion, aprobar) None
    }
    class ServicioReportes {
        +ocupacion(periodo) list
        +ingresos_netos(periodo) int
        +resultado_por_salida(periodo) list
    }

    class Seguridad {
        +hashear(clave) str
        +verificar(clave, hash) bool
        +validar_formato(clave) bool
        +cifrar(texto) str
        +descifrar(token) str
        +indice_hmac(rut) str
    }

    class RepositorioBase {
        <<abstract>>
        #conexion: ConexionSQL
        +crear(obj) int
        +obtener(id) object
        +listar() list
        +actualizar(obj) bool
        +eliminar(id) bool
    }
    class RepositorioUsuarios {
        +buscar_por_nombre(nombre) Usuario
    }
    class RepositorioClientes {
        +buscar_por_rut_idx(idx) Cliente
    }
    class RepositorioCatalogo {
        +salidas_vigentes() list
        +agenda_guia(id_guia) list
    }
    class RepositorioReservas {
        +confirmar_con_pago(reserva, pago) str
        +historial(vendedor, paquete) list
    }
    class RepositorioCancelaciones {
        +registrar(cancelacion) int
        +aprobar_con_devolucion(c, d) None
    }
    class RepositorioReportes

    class ConexionSQL {
        -ruta: str (datos_locales/)
        +conectar() Connection
        +transaccion() Context
    }
    class Sincronizacion {
        +registrar_operacion(id_evento, datos) None
        +enviar_pendientes() int
    }
    class ConexionSupabase {
        -config: dict (desde .env)
        +conectar() Connection
        +aplicar_operacion(id_evento, datos) bool
    }

    ServicioAcceso ..> RepositorioUsuarios
    ServicioAcceso ..> Seguridad
    ServicioUsuarios ..> RepositorioUsuarios
    ServicioUsuarios ..> Seguridad
    ServicioClientes ..> RepositorioClientes
    ServicioClientes ..> Seguridad
    ServicioCatalogo ..> RepositorioCatalogo
    ServicioReservas ..> RepositorioReservas
    ServicioCancelaciones ..> RepositorioCancelaciones
    ServicioReportes ..> RepositorioReportes

    RepositorioBase <|-- RepositorioUsuarios
    RepositorioBase <|-- RepositorioClientes
    RepositorioBase <|-- RepositorioCatalogo
    RepositorioBase <|-- RepositorioReservas
    RepositorioBase <|-- RepositorioCancelaciones
    RepositorioBase <|-- RepositorioReportes

    RepositorioBase --> ConexionSQL : usa
    RepositorioReservas ..> Sincronizacion : misma transacción
    RepositorioCancelaciones ..> Sincronizacion : misma transacción
    Sincronizacion --> ConexionSQL : lee pendientes
    Sincronizacion --> ConexionSupabase : envía con id único

    note for Seguridad "bcrypt: hash con sal propia\nRUT y contacto cifrados\nHMAC con clave separada para buscar RUT"
    note for ConexionSupabase "Credenciales en .env (python-dotenv)\nTLS con certificado verificado"
    note for RepositorioReservas "Revalida cupos y guarda reserva, pago\ny operación pendiente; rollback si falla"
```

| Archivo | Clase |
|---|---|
| `aplicacion/servicio_*.py` | `ServicioAcceso`, `ServicioUsuarios`, `ServicioCatalogo`, `ServicioClientes`, `ServicioReservas`, `ServicioCancelaciones`, `ServicioReportes` |
| `infraestructura/seguridad.py` | `Seguridad` |
| `infraestructura/repositorio_*.py` | Repositorios (catálogo incluye destinos, guías, paquetes y salidas; reservas incluye pagos; cancelaciones incluye devoluciones) |
| `sqlite/conexion_sql.py` | `ConexionSQL` |
| `infraestructura/sincronizacion.py` | `Sincronizacion` |
| `infraestructura/conexion_supabase.py` | `ConexionSupabase` |

## Cómo se aplican los cuatro pilares de la POO

- **Herencia:** `Cliente`, `Usuario` y `Guia` comparten los datos de contacto y operaciones de `Persona`. Los repositorios heredan el contrato CRUD de `RepositorioBase`.
- **Abstracción:** `Persona` y `RepositorioBase` expresan lo común de sus subclases. La aplicación trabaja con los contratos que necesitan sus operaciones.
- **Encapsulamiento:** `Usuario` verifica las credenciales con `verificar_contrasena()`. La interfaz recibe solo el resultado y el hash se queda en la capa de acceso autorizada.
- **Polimorfismo:** cada repositorio implementa crear, obtener, listar, actualizar y eliminar según su entidad. Los servicios llaman a la misma operación con distintos repositorios.
