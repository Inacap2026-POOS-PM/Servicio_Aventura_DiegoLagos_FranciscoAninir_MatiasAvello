# 05 · Modelo relacional

El modelo tiene **11 tablas de negocio** y una tabla de eventos en SQLite y dos tablas auxiliares al habilitar la sincronización. `paquete` describe el recorrido y `salida` conserva sus condiciones de venta. Cada reserva se vincula a una salida concreta, a un cliente y al vendedor. `pago`, `cancelacion` y `devolucion` conservan el historial financiero.

| Script de `supabase/sql/` | Tablas |
|---|---|
| `01_usuarios_y_clientes.sql` | `configuracion`, `usuario`, `cliente` |
| `02_destinos_paquetes_y_salidas.sql` | `destino`, `paquete`, `paquete_destino`, `guia`, `salida` |
| `03_reservas_y_pagos.sql` | `reserva`, `pago` |
| `04_cancelaciones_y_devoluciones.sql` | `cancelacion`, `devolucion` |
| `05_operaciones_sincronizadas.sql` | `operacion_sincronizada` y funciones RPC |
| `06_autorizar_equipo.sql` | Autoriza la cuenta técnica en `configuracion`. No crea tablas. |

- Los campos terminados en `_cif` se guardan **cifrados**. Los terminados en `_idx` son un **índice HMAC** que permite buscar el RUT o el teléfono del cliente y el correo de una cuenta sin descifrar.
- En `salida`, `entradas_clp` y `precio_clp` reflejan los importes de publicación. La tarifa de `destino` puede cambiar. El detalle histórico por destino no se guarda por separado.
- Los importes se guardan en **pesos enteros** (`_clp`).
- Los cupos libres no se guardan: se calculan como `cupo_maximo` menos los cupos vigentes (confirmados menos cancelaciones aprobadas).
- En modo local, `operacion_sincronizada` registra el evento de venta. En modo vinculado, `solicitud_remota` mantiene el pedido cifrado. En PostgreSQL la tabla de operaciones guarda la respuesta por código y evita duplicados.
- El diagrama usa tipos lógicos del modelo local. La tabla remota de usuarios no recibe contraseñas ni hashes. `SalidaCatalogo` es una consulta de salidas y destinos, sin tabla nueva.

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
    USUARIO ||--o{ CANCELACION : "solicita"
    USUARIO |o--o{ CANCELACION : "resuelve"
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
        INTEGER bloqueo_hasta
        INTEGER version_acceso
    }

    CLIENTE {
        INTEGER id_cliente PK
        TEXT nombre_cif
        TEXT apellido_cif
        TEXT rut_cif
        TEXT rut_idx UK
        TEXT telefono_idx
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

    USUARIO ||--o{ SOLICITUD_REMOTA : registra
    CLIENTE ||--o{ SOLICITUD_REMOTA : solicita
    SALIDA ||--o{ SOLICITUD_REMOTA : recibe
    SOLICITUD_REMOTA {
        TEXT codigo PK
        INTEGER id_vendedor FK
        INTEGER id_cliente FK
        INTEGER id_salida FK
        TEXT solicitud_cif
        TEXT estado "pendiente / confirmada / requiere_revision"
        TEXT respuesta_cif
        INTEGER intentos
        INTEGER proximo_intento
        TEXT fecha
    }
    CONFIGURACION_SINCRONIZACION {
        INTEGER id PK
        TEXT origen UK
        TEXT proyecto
        TEXT refresh_cif
        INTEGER vinculada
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

En SQLite las correcciones de observaciones conservan el vendedor de la venta. Un evento `observacion_corregida` identifica al autor y la reserva, con el nuevo texto cifrado. Las devoluciones se asocian al pago original y a una única cancelación.

| Control | Regla y ejemplo |
|---|---|
| Venta completa | Cantidad y precio unitario positivos. El monto pagado coincide con su producto. |
| Cancelación parcial | Con 3 cupos a $20.000, devolver 1 registra un reembolso de $20.000 al medio original y deja 2 cupos activos. |
| Cancelación total | Mientras está pendiente, los cupos siguen activos. Al aprobarla se registra la devolución y se liberan los cupos vigentes. Un rechazo conserva la reserva. |
| Ocupación | Con 2 cupos activos de 10, la ocupación es del 20 %. |
| Resultado del período | Ingresos netos = pagos − devoluciones. Resultado estimado = ingresos netos − gastos fijos − (entradas + gasto variable) × cupos activos. |
