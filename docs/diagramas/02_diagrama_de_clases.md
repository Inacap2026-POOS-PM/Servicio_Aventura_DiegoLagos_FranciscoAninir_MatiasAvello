# 02 · Diagrama de clases

Sigue la estructura de carpetas del proyecto, separada en capas:

```
presentacion/  →  aplicacion/  →  dominio/
                      ↓
               infraestructura/  →  Supabase (en línea) / sqlite/ (local)
```

Está dividido en dos partes para que se lea bien: **dominio** (las clases del negocio) e **infraestructura y servicios** (cómo se guardan los datos y cómo se protege el acceso).

Visibilidad: `-` privado · `#` protegido · `+` público

## 2.1 Dominio (`dominio/`)

```mermaid
classDiagram
    direction TB

    class Persona {
        <<abstract>>
        #nombre: str
        #telefono: str
        #correo: str
        +validar_correo() bool
        +validar_telefono() bool
    }

    class Cliente {
        -id_cliente: int
        -rut: str
        +validar_rut() bool
    }

    class Usuario {
        -id_usuario: int
        -nombre_usuario: str
        -hash_contrasena: str
        -rol: str
        -activo: bool
        -intentos_fallidos: int
        +verificar_contrasena(clave) bool
        +tiene_permiso(accion) bool
        +registrar_intento_fallido() None
    }

    class Destino {
        -id_destino: int
        -nombre: str
        -descripcion: str
        -ubicacion: str
        -costo_entrada: float
        -disponible: bool
        +validar() bool
    }

    class Paquete {
        -id_paquete: int
        -nombre: str
        -descripcion: str
        -margen: float
        -destinos: list~Destino~
        +agregar_destino(destino) None
        +calcular_costo_base() float
        +calcular_precio_final() float
        +copiar() Paquete
    }

    class Salida {
        -id_salida: int
        -paquete: Paquete
        -fecha_inicio: date
        -fecha_termino: date
        -punto_encuentro: str
        -cupo_maximo: int
        -guia: str
        -estado: str
        +cupos_disponibles(reservados) int
        +esta_disponible() bool
        +se_cruza_con(otra) bool
    }

    class Reserva {
        -id_reserva: int
        -codigo: str
        -salida: Salida
        -cliente: Cliente
        -agente: Usuario
        -cantidad_personas: int
        -observaciones: str
        -movilizacion: bool
        -monto_total: float
        -fecha_reserva: datetime
        -estado: str
        +calcular_total() float
        +saldo_pendiente() float
        +confirmar() None
        +cancelar() None
    }

    class Pago {
        -id_pago: int
        -reserva: Reserva
        -monto: float
        -metodo: str
        -fecha_pago: datetime
        +validar_monto(saldo) bool
    }

    class Cancelacion {
        -id_cancelacion: int
        -reserva: Reserva
        -usuario: Usuario
        -motivo: str
        -fecha_cancelacion: datetime
        +dias_de_anticipacion() int
        +porcentaje_devolucion() float
    }

    class Devolucion {
        -id_devolucion: int
        -cancelacion: Cancelacion
        -monto: float
        -metodo: str
        -fecha_devolucion: datetime
        -estado: str
        +calcular_monto(total_pagado) float
    }

    Persona <|-- Cliente
    Persona <|-- Usuario

    Paquete "*" o-- "1..*" Destino : incluye
    Salida "*" --> "1" Paquete : programa
    Reserva "*" --> "1" Salida : reserva
    Reserva "*" --> "1" Cliente : pertenece a
    Reserva "*" --> "1" Usuario : registrada por (agente)
    Reserva "1" *-- "0..*" Pago : pagos
    Cancelacion "0..1" --> "1" Reserva : cancela
    Cancelacion "*" --> "1" Usuario : registrada por
    Cancelacion "1" *-- "0..1" Devolucion : genera
```

### Relaciones principales

| Relación | Tipo | Multiplicidad | Por qué |
|---|---|---|---|
| Paquete – Destino | Agregación | * a 1..* | Un paquete combina uno o más destinos; el destino sigue existiendo aunque se borre el paquete. |
| Salida – Paquete | Asociación | * a 1 | Un paquete se puede vender en varias fechas. Cada **salida** es una fecha concreta, con su cupo y su guía. Así se reutiliza un paquete sin copiarlo entero. |
| Reserva – Salida | Asociación | * a 1 | Se reserva una salida concreta (fecha), no el paquete en general. |
| Reserva – Cliente / Usuario | Asociación | * a 1 | Cada reserva guarda su cliente y el agente que la registró. |
| Reserva – Pago | Composición | 1 a 0..* | Una reserva puede pagarse en partes (abono y saldo). Un pago no existe sin su reserva. |
| Cancelacion – Reserva | Asociación | 0..1 a 1 | Una reserva se cancela una sola vez. |
| Cancelacion – Devolucion | Composición | 1 a 0..1 | Si corresponde devolver dinero, la cancelación genera una devolución. |

## 2.2 Servicios e infraestructura (`aplicacion/`, `infraestructura/`, `sqlite/`)

```mermaid
classDiagram
    direction TB

    class ServicioAcceso {
        -repo_usuarios: RepositorioUsuarios
        -seguridad: Seguridad
        +iniciar_sesion(usuario, clave) Usuario
        +cerrar_sesion() None
    }
    class ServicioUsuarios {
        +crear_usuario(datos) int
        +cambiar_rol(id, rol) None
        +desactivar(id) None
    }
    class ServicioCatalogo {
        +crear_paquete(datos) int
        +programar_salida(datos) int
        +listar_salidas_disponibles() list
    }
    class ServicioClientes {
        +registrar(datos) int
        +buscar_por_rut(rut) Cliente
    }
    class ServicioReservas {
        +reservar(salida, cliente, cantidad) Reserva
        +registrar_pago(reserva, monto, metodo) Pago
        +buscar(codigo_o_rut) list
    }
    class ServicioCancelaciones {
        +cancelar(reserva, motivo) Cancelacion
        +registrar_devolucion(cancelacion) Devolucion
    }
    class ServicioReportes {
        +ventas_por_agente(desde, hasta) list
        +ocupacion_por_salida() list
        +ingresos_y_devoluciones(desde, hasta) dict
    }

    class Seguridad {
        +hashear(clave) str
        +verificar(clave, hash) bool
        +validar_formato(clave) bool
    }

    class RepositorioBase {
        <<abstract>>
        #conexion
        +crear(obj) int
        +obtener(id) object
        +listar() list
        +actualizar(obj) bool
        +eliminar(id) bool
    }
    class RepositorioUsuarios
    class RepositorioClientes
    class RepositorioCatalogo
    class RepositorioReservas {
        +registrar_con_cupos(reserva) int
        +registrar_pago(pago) int
    }
    class RepositorioCancelaciones {
        +registrar_cancelacion(c) int
        +registrar_devolucion(d) int
    }
    class RepositorioReportes

    class ConexionSupabase {
        -config: dict (desde .env)
        +conectar() Connection
        +hay_conexion() bool
    }
    class ConexionSQL {
        -ruta: str (datos_locales/)
        +conectar() Connection
    }
    class Sincronizacion {
        +encolar(operacion) None
        +sincronizar_pendientes() int
    }

    ServicioAcceso ..> Seguridad
    ServicioUsuarios ..> Seguridad
    ServicioAcceso ..> RepositorioUsuarios
    ServicioUsuarios ..> RepositorioUsuarios
    ServicioClientes ..> RepositorioClientes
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

    RepositorioBase --> ConexionSupabase : en línea
    RepositorioBase --> Sincronizacion : sin conexión
    Sincronizacion --> ConexionSQL : guarda local
    Sincronizacion --> ConexionSupabase : envía pendientes

    note for Seguridad "bcrypt: hash con sal\nbloqueo tras 3 intentos fallidos"
    note for ConexionSupabase "Credenciales en .env (python-dotenv)\nnunca en el código ni en el repo"
    note for RepositorioReservas "Transacción: valida cupos y hace\ncommit, o rollback si se excede el máximo"
```

## Cómo se aplican los cuatro pilares de la POO

- **Herencia:** `Cliente` y `Usuario` heredan de `Persona` los datos de contacto y sus validaciones. Los seis repositorios heredan de `RepositorioBase` las operaciones CRUD.
- **Abstracción:** `Persona` y `RepositorioBase` son abstractas: definen lo común, pero no se crean objetos de ellas.
- **Encapsulamiento:** todos los atributos son privados o protegidos. El hash de la contraseña nunca sale de `Usuario`, y el estado de una `Reserva` solo cambia con `confirmar()` o `cancelar()`.
- **Polimorfismo:** cada repositorio redefine los métodos de `RepositorioBase` con su propia consulta SQL, pero todos se usan igual.
