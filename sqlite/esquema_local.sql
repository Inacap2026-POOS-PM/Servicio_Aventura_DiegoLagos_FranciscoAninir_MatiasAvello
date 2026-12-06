
CREATE TABLE IF NOT EXISTS usuario (
    id_usuario INTEGER PRIMARY KEY,
    nombre_usuario TEXT NOT NULL COLLATE NOCASE UNIQUE,
    nombre_cif TEXT NOT NULL,
    telefono_cif TEXT NOT NULL,
    correo_cif TEXT NOT NULL,
    correo_idx TEXT NOT NULL UNIQUE,
    hash_clave TEXT NOT NULL,
    rol TEXT NOT NULL CHECK (
        rol IN ('superadministrador', 'administrador', 'vendedor')
    ),
    activo INTEGER NOT NULL DEFAULT 1 CHECK (activo IN (0, 1)),
    fallos INTEGER NOT NULL DEFAULT 0 CHECK (fallos BETWEEN 0 AND 3),
    bloqueo_hasta INTEGER,
    version_acceso INTEGER NOT NULL DEFAULT 1 CHECK (version_acceso >= 1),
    CHECK (rol <> 'superadministrador' OR activo = 1)
) STRICT;


CREATE UNIQUE INDEX IF NOT EXISTS usuario_super_unico
ON usuario(rol)
WHERE rol = 'superadministrador';


CREATE TABLE IF NOT EXISTS cliente (
    id_cliente INTEGER PRIMARY KEY,
    nombre_cif TEXT NOT NULL,
    apellido_cif TEXT NOT NULL,
    rut_cif TEXT NOT NULL,
    rut_idx TEXT NOT NULL UNIQUE,
    telefono_cif TEXT NOT NULL,
    telefono_idx TEXT NOT NULL,
    correo_cif TEXT NOT NULL
) STRICT;


CREATE INDEX IF NOT EXISTS cliente_telefono
ON cliente(telefono_idx);


CREATE TABLE IF NOT EXISTS destino (
    id_destino INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL CHECK (length(trim(nombre)) > 0),
    descripcion TEXT NOT NULL,
    ubicacion TEXT NOT NULL,
    disponible INTEGER NOT NULL DEFAULT 1 CHECK (disponible IN (0, 1)),
    entrada_clp INTEGER NOT NULL CHECK (entrada_clp >= 0)
) STRICT;


CREATE TABLE IF NOT EXISTS paquete (
    id_paquete INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL CHECK (length(trim(nombre)) > 0),
    descripcion TEXT NOT NULL,
    activo INTEGER NOT NULL DEFAULT 1 CHECK (activo IN (0, 1))
) STRICT;


CREATE TABLE IF NOT EXISTS paquete_destino (
    id_paquete INTEGER NOT NULL REFERENCES paquete,
    id_destino INTEGER NOT NULL REFERENCES destino,
    orden_visita INTEGER NOT NULL CHECK (orden_visita > 0),
    PRIMARY KEY (id_paquete, id_destino),
    UNIQUE (id_paquete, orden_visita)
) STRICT;


CREATE TABLE IF NOT EXISTS guia (
    id_guia INTEGER PRIMARY KEY,
    nombre_cif TEXT NOT NULL,
    telefono_cif TEXT NOT NULL,
    correo_cif TEXT NOT NULL,
    dias_habilitados TEXT NOT NULL
) STRICT;


CREATE TABLE IF NOT EXISTS salida (
    id_salida INTEGER PRIMARY KEY,
    id_paquete INTEGER NOT NULL REFERENCES paquete,
    id_guia INTEGER NOT NULL REFERENCES guia,
    inicio TEXT NOT NULL CHECK (date(inicio, '+0 days') IS inicio),
    termino TEXT NOT NULL CHECK (
        date(termino, '+0 days') IS termino AND termino >= inicio
    ),
    lugar TEXT NOT NULL CHECK (length(trim(lugar)) > 0),
    cupo_maximo INTEGER NOT NULL CHECK (cupo_maximo > 0),
    estado TEXT NOT NULL,
    entradas_clp INTEGER NOT NULL CHECK (entradas_clp >= 0),
    gasto_var_clp INTEGER NOT NULL CHECK (gasto_var_clp >= 0),
    gasto_fijo_clp INTEGER NOT NULL CHECK (gasto_fijo_clp >= 0),
    pax_previstos INTEGER NOT NULL CHECK (
        pax_previstos BETWEEN 1 AND cupo_maximo
    ),
    margen_pct REAL NOT NULL CHECK (
        margen_pct >= 0 AND margen_pct < 100
    ),
    precio_clp INTEGER NOT NULL CHECK (precio_clp > 0)
) STRICT;


CREATE TABLE IF NOT EXISTS reserva (
    id_reserva INTEGER PRIMARY KEY,
    id_salida INTEGER NOT NULL REFERENCES salida,
    id_cliente INTEGER NOT NULL REFERENCES cliente,
    id_vendedor INTEGER NOT NULL REFERENCES usuario,
    codigo TEXT NOT NULL UNIQUE,
    cantidad_inicial INTEGER NOT NULL CHECK (cantidad_inicial > 0),
    fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    precio_unit_clp INTEGER NOT NULL CHECK (precio_unit_clp > 0),
    estado TEXT NOT NULL,
    observaciones_cif TEXT,
    movilizacion INTEGER CHECK (movilizacion IN (0, 1))
) STRICT;


CREATE INDEX IF NOT EXISTS reserva_salida
ON reserva(id_salida);


CREATE TABLE IF NOT EXISTS pago (
    id_pago INTEGER PRIMARY KEY,
    id_reserva INTEGER NOT NULL UNIQUE REFERENCES reserva,
    monto_clp INTEGER NOT NULL CHECK (monto_clp > 0),
    medio TEXT NOT NULL CHECK (length(trim(medio)) > 0),
    fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
) STRICT;


CREATE TABLE IF NOT EXISTS cancelacion (
    id_cancelacion INTEGER PRIMARY KEY,
    id_reserva INTEGER NOT NULL REFERENCES reserva,
    solicitado_por INTEGER NOT NULL REFERENCES usuario,
    resuelto_por INTEGER REFERENCES usuario,
    cantidad INTEGER NOT NULL CHECK (cantidad > 0),
    tipo TEXT NOT NULL CHECK (tipo IN ('parcial', 'total')),
    estado TEXT NOT NULL CHECK (
        estado IN ('pendiente', 'aprobada', 'rechazada')
    ),
    motivo_cif TEXT NOT NULL,
    fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
) STRICT;


CREATE TABLE IF NOT EXISTS devolucion (
    id_devolucion INTEGER PRIMARY KEY,
    id_cancelacion INTEGER NOT NULL UNIQUE REFERENCES cancelacion,
    id_pago INTEGER NOT NULL REFERENCES pago,
    monto_clp INTEGER NOT NULL CHECK (monto_clp > 0),
    fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
) STRICT;


CREATE TABLE IF NOT EXISTS operacion_sincronizada (
    id_evento TEXT PRIMARY KEY,
    tipo TEXT NOT NULL,
    datos_json TEXT NOT NULL,
    fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    estado TEXT NOT NULL DEFAULT 'pendiente' CHECK (
        estado IN ('pendiente', 'enviada')
    ),
    intentos INTEGER NOT NULL DEFAULT 0 CHECK (intentos >= 0)
) STRICT;
