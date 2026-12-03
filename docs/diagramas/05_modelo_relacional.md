# 05 · Modelo relacional

Las tablas siguen el orden de los scripts de `supabase/sql/`:

| Script | Tablas |
|---|---|
| `01_usuarios_y_clientes.sql` | `usuario`, `cliente` |
| `02_destinos_paquetes_y_salidas.sql` | `destino`, `paquete`, `paquete_destino`, `salida` |
| `03_reservas_y_pagos.sql` | `reserva`, `pago` |
| `04_cancelaciones_y_devoluciones.sql` | `cancelacion`, `devolucion` |
| `05_operaciones_sincronizadas.sql` | `operacion_sincronizada` |

- `paquete_destino` resuelve la relación muchos a muchos entre paquetes y destinos.
- Los cupos libres de una salida **no se guardan**: se calculan como `cupo_maximo` menos las personas de las reservas activas.
- El saldo de una reserva tampoco se guarda: es `monto_total` menos la suma de sus pagos.
- `usuario` guarda solo el hash de la contraseña (60 caracteres, formato de bcrypt).
- `operacion_sincronizada` es la cola de operaciones hechas sin conexión, que se envían a Supabase después. `sqlite/esquema_local.sql` tiene las mismas tablas.

```mermaid
erDiagram
    USUARIO ||--o{ RESERVA : "registra"
    CLIENTE ||--o{ RESERVA : "tiene"
    PAQUETE ||--|{ PAQUETE_DESTINO : "incluye"
    DESTINO ||--o{ PAQUETE_DESTINO : "está en"
    PAQUETE ||--o{ SALIDA : "se programa en"
    SALIDA ||--o{ RESERVA : "recibe"
    RESERVA ||--o{ PAGO : "se paga con"
    RESERVA ||--o| CANCELACION : "se cancela con"
    USUARIO ||--o{ CANCELACION : "registra"
    CANCELACION ||--o| DEVOLUCION : "genera"

    USUARIO {
        INT id_usuario PK
        VARCHAR(80) nombre
        VARCHAR(15) telefono
        VARCHAR(100) correo
        VARCHAR(40) nombre_usuario UK
        CHAR(60) hash_contrasena
        VARCHAR(20) rol "agente / administrador / superadministrador"
        BOOLEAN activo
        INT intentos_fallidos
    }

    CLIENTE {
        INT id_cliente PK
        VARCHAR(12) rut UK
        VARCHAR(80) nombre
        VARCHAR(15) telefono
        VARCHAR(100) correo
    }

    DESTINO {
        INT id_destino PK
        VARCHAR(80) nombre
        VARCHAR(200) descripcion
        VARCHAR(100) ubicacion
        DECIMAL(10_2) costo_entrada
        BOOLEAN disponible
    }

    PAQUETE {
        INT id_paquete PK
        VARCHAR(80) nombre
        VARCHAR(200) descripcion
        DECIMAL(10_2) margen
    }

    PAQUETE_DESTINO {
        INT id_paquete PK, FK
        INT id_destino PK, FK
    }

    SALIDA {
        INT id_salida PK
        INT id_paquete FK
        DATE fecha_inicio
        DATE fecha_termino
        VARCHAR(100) punto_encuentro
        INT cupo_maximo
        VARCHAR(80) guia
        VARCHAR(15) estado
    }

    RESERVA {
        INT id_reserva PK
        VARCHAR(12) codigo UK
        INT id_salida FK
        INT id_cliente FK
        INT id_usuario FK
        INT cantidad_personas
        VARCHAR(200) observaciones
        BOOLEAN movilizacion
        DECIMAL(10_2) monto_total
        DATETIME fecha_reserva
        VARCHAR(20) estado "pendiente_pago / confirmada / cancelada"
    }

    PAGO {
        INT id_pago PK
        INT id_reserva FK
        DECIMAL(10_2) monto
        VARCHAR(20) metodo "efectivo / debito / credito / transferencia"
        DATETIME fecha_pago
    }

    CANCELACION {
        INT id_cancelacion PK
        INT id_reserva FK, UK
        INT id_usuario FK
        VARCHAR(200) motivo
        DATETIME fecha_cancelacion
    }

    DEVOLUCION {
        INT id_devolucion PK
        INT id_cancelacion FK, UK
        DECIMAL(10_2) monto
        VARCHAR(20) metodo
        DATETIME fecha_devolucion
        VARCHAR(15) estado "pendiente / pagada"
    }

    OPERACION_SINCRONIZADA {
        INT id_operacion PK
        VARCHAR(40) tabla
        VARCHAR(10) operacion "INSERT / UPDATE / DELETE"
        TEXT datos_json
        DATETIME fecha_operacion
        BOOLEAN sincronizada
    }
```

> **Leyenda:** PK = clave primaria · FK = clave foránea · UK = valor único. `DECIMAL(10_2)` equivale a `DECIMAL(10,2)` (Mermaid no permite la coma dentro del tipo).
