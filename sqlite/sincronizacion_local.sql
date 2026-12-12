CREATE TABLE IF NOT EXISTS configuracion_sincronizacion (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    origen TEXT NOT NULL UNIQUE,
    proyecto TEXT,
    refresh_cif TEXT,
    vinculada INTEGER NOT NULL DEFAULT 0 CHECK (vinculada IN (0, 1))
) STRICT;

CREATE TABLE IF NOT EXISTS solicitud_remota (
    codigo TEXT PRIMARY KEY,
    id_vendedor INTEGER NOT NULL REFERENCES usuario(id_usuario),
    id_cliente INTEGER NOT NULL REFERENCES cliente(id_cliente),
    id_salida INTEGER NOT NULL REFERENCES salida(id_salida),
    solicitud_cif TEXT NOT NULL,
    estado TEXT NOT NULL DEFAULT 'pendiente'
        CHECK (estado IN ('pendiente', 'confirmada', 'requiere_revision')),
    respuesta_cif TEXT,
    intentos INTEGER NOT NULL DEFAULT 0 CHECK (intentos >= 0),
    proximo_intento INTEGER NOT NULL DEFAULT 0,
    fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
) STRICT;
CREATE INDEX IF NOT EXISTS solicitud_remota_pendiente
ON solicitud_remota(estado, proximo_intento);