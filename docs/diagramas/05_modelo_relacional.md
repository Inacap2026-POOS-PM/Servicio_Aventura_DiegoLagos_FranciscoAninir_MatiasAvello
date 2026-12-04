# 05 · Modelo relacional

El modelo tiene **11 tablas de negocio** y una tabla de soporte para la sincronización. `paquete` describe el recorrido y `salida` conserva sus condiciones de venta. Cada reserva se vincula a una salida concreta, a un cliente y al vendedor. `pago`, `cancelacion` y `devolucion` conservan el historial financiero.

| Script de `supabase/sql/` | Tablas |
|---|---|
| `01_usuarios_y_clientes.sql` | `usuario`, `cliente` |
| `02_destinos_paquetes_y_salidas.sql` | `destino`, `paquete`, `paquete_destino`, `guia`, `salida` |
| `03_reservas_y_pagos.sql` | `reserva`, `pago` |
| `04_cancelaciones_y_devoluciones.sql` | `cancelacion`, `devolucion` |
| `05_operaciones_sincronizadas.sql` | `operacion_sincronizada` |

- Los campos terminados en `_cif` se guardan **cifrados**. Los terminados en `_idx` son un **índice HMAC** que permite buscar el RUT o el correo normalizado sin descifrar.
- Los importes se guardan en **pesos enteros** (`_clp`).
- Los cupos libres no se guardan: se calculan como `cupo_maximo` menos los cupos vigentes (confirmados menos cancelaciones aprobadas).
- `operacion_sincronizada` guarda en SQLite la operación pendiente con un ID único. Supabase registra ese ID para aplicar cada operación una sola vez.

```mermaid
erDiagram
    DESTINO ||--o{ PAQUETE_DESTINO : "está en"
    PAQUETE ||--|{ PAQUETE_DESTINO : "incluye"
    PAQUETE ||--o{ SALIDA : "se programa en"
    GUIA ||--o{ SALIDA : "guía"
    SALIDA ||--o{ RESERVA : "recibe"
    USUARIO ||--o{ RESERVA : "vende"
    CLIENTE ||--o{ RESERVA : "compra"
    RESERVA ||--|| PAGO : "se paga con"
    RESERVA ||--o{ CANCELACION : "puede tener"
    USUARIO ||--o{ CANCELACION : "solicita / resuelve"
    CANCELACION ||--o| DEVOLUCION : "origina"
    PAGO ||--o{ DEVOLUCION : "se devuelve por"

    DESTINO {
        INTEGER id_destino PK
        TEXT nombre
        TEXT descripcion
        TEXT ubicacion
        BOOLEAN disponible
        INTEGER entrada_clp
    }

    PAQUETE_DESTINO {
        INTEGER id_paquete PK, FK
        INTEGER id_destino PK, FK
        INTEGER orden_visita
    }

    PAQUETE {
        INTEGER id_paquete PK
        TEXT nombre
        TEXT descripcion
        BOOLEAN activo
    }

    GUIA {
        INTEGER id_guia PK
        TEXT nombre_cif
        TEXT telefono_cif
        TEXT correo_cif
        TEXT dias_habilitados
    }

    SALIDA {
        INTEGER id_salida PK
        INTEGER id_paquete FK
        INTEGER id_guia FK
        DATE inicio
        DATE termino
        TEXT lugar
        INTEGER cupo_maximo
        TEXT estado
        INTEGER entradas_clp "unitario"
        INTEGER gasto_var_clp "unitario"
        INTEGER gasto_fijo_clp "por salida"
        INTEGER pax_previstos
        REAL margen_pct
        INTEGER precio_clp "unitario"
    }

    USUARIO {
        INTEGER id_usuario PK
        TEXT nombre_usuario UK
        TEXT nombre_cif
        TEXT telefono_cif
        TEXT correo_cif
        TEXT correo_idx UK
        TEXT hash_clave
        TEXT rol "vendedor / administrador / superadministrador"
        BOOLEAN activo
        INTEGER fallos
        DATETIME bloqueo_hasta
    }

    CLIENTE {
        INTEGER id_cliente PK
        TEXT nombre_cif
        TEXT apellido_cif
        TEXT rut_cif
        TEXT rut_idx UK
        TEXT telefono_cif
        TEXT correo_cif
    }

    RESERVA {
        INTEGER id_reserva PK
        INTEGER id_salida FK
        INTEGER id_cliente FK
        INTEGER id_vendedor FK "USUARIO"
        TEXT codigo UK
        INTEGER cantidad_inicial
        DATETIME fecha
        INTEGER precio_unit_clp
        TEXT estado
        TEXT observaciones_cif
        BOOLEAN movilizacion "pendiente de confirmar"
    }

    CANCELACION {
        INTEGER id_cancelacion PK
        INTEGER id_reserva FK
        INTEGER solicitado_por FK "USUARIO"
        INTEGER resuelto_por FK "USUARIO"
        INTEGER cantidad
        TEXT tipo "parcial / total"
        TEXT estado "pendiente / aprobada / rechazada"
        TEXT motivo_cif
        DATETIME fecha
    }

    PAGO {
        INTEGER id_pago PK
        INTEGER id_reserva FK, UK
        INTEGER monto_clp
        TEXT medio
        DATETIME fecha
    }

    DEVOLUCION {
        INTEGER id_devolucion PK
        INTEGER id_cancelacion FK, UK
        INTEGER id_pago FK
        INTEGER monto_clp
        DATETIME fecha
    }

    OPERACION_SINCRONIZADA {
        TEXT id_evento PK "ID único"
        TEXT tipo
        TEXT datos_json
        DATETIME fecha
        TEXT estado "pendiente / enviada"
        INTEGER intentos
    }
```

> **Leyenda:** PK = clave primaria · FK = clave foránea · UK = valor único.

## Integridad de las reservas y los reportes

| Control | Regla y ejemplo |
|---|---|
| Venta completa | Cantidad y precio unitario positivos. El monto pagado coincide con su producto. |
| Cancelación parcial | Con 3 cupos a $20.000, devolver 1 registra un reembolso de $20.000 al medio original y deja 2 cupos activos. |
| Cancelación total | Mientras está pendiente, los cupos siguen activos. Al aprobarla se registra la devolución y se liberan los cupos vigentes. Un rechazo conserva la reserva. |
| Ocupación | Con 2 cupos activos de 10, la ocupación es del 20 %. |
| Resultado del período | Ingresos netos = pagos − devoluciones. |
