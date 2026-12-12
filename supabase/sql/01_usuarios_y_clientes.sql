-- Ejecutar 01 a 05, en orden, en un proyecto nuevo de Supabase.
-- Una instalación SQLite autorizada por proyecto. No contiene contraseñas.
BEGIN;
CREATE SCHEMA IF NOT EXISTS aventura;
REVOKE ALL ON SCHEMA aventura FROM PUBLIC, anon, authenticated;

CREATE TABLE IF NOT EXISTS aventura.configuracion (
    id integer PRIMARY KEY CHECK (id = 1),
    propietario uuid NOT NULL REFERENCES auth.users(id),
    origen uuid UNIQUE,
    habilitada boolean NOT NULL DEFAULT true
);

CREATE TABLE IF NOT EXISTS aventura.usuario (
    id_usuario bigint PRIMARY KEY,
    nombre_usuario text NOT NULL UNIQUE,
    nombre_cif text NOT NULL,
    telefono_cif text NOT NULL,
    correo_cif text NOT NULL,
    rol text NOT NULL CHECK (rol IN ('superadministrador', 'administrador', 'vendedor')),
    activo integer NOT NULL CHECK (activo IN (0, 1)),
    version_acceso bigint NOT NULL CHECK (version_acceso > 0)
);
-- Las contraseñas y hashes de las cuentas locales NO se suben a esta tabla.
CREATE UNIQUE INDEX IF NOT EXISTS usuario_super_unico ON aventura.usuario(rol)
WHERE rol = 'superadministrador';

CREATE TABLE IF NOT EXISTS aventura.cliente (
    id_cliente bigint PRIMARY KEY,
    nombre_cif text NOT NULL,
    apellido_cif text NOT NULL,
    rut_cif text NOT NULL,
    rut_idx text NOT NULL UNIQUE,
    telefono_cif text NOT NULL,
    telefono_idx text NOT NULL,
    correo_cif text NOT NULL
);
CREATE INDEX IF NOT EXISTS cliente_telefono ON aventura.cliente(telefono_idx);

ALTER TABLE aventura.configuracion ENABLE ROW LEVEL SECURITY;
ALTER TABLE aventura.usuario ENABLE ROW LEVEL SECURITY;
ALTER TABLE aventura.cliente ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON ALL TABLES IN SCHEMA aventura FROM PUBLIC, anon, authenticated;
COMMIT;