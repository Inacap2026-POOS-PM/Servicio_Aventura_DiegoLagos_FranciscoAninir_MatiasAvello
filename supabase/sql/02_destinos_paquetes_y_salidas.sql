BEGIN;
CREATE TABLE IF NOT EXISTS aventura.destino (
    id_destino bigint PRIMARY KEY,
    nombre text NOT NULL CHECK (length(trim(nombre)) > 0),
    descripcion text NOT NULL,
    ubicacion text NOT NULL,
    disponible integer NOT NULL CHECK (disponible IN (0, 1)),
    entrada_clp bigint NOT NULL CHECK (entrada_clp >= 0)
);
CREATE TABLE IF NOT EXISTS aventura.paquete (
    id_paquete bigint PRIMARY KEY,
    nombre text NOT NULL CHECK (length(trim(nombre)) > 0),
    descripcion text NOT NULL,
    activo integer NOT NULL CHECK (activo IN (0, 1))
);
CREATE TABLE IF NOT EXISTS aventura.paquete_destino (
    id_paquete bigint NOT NULL REFERENCES aventura.paquete,
    id_destino bigint NOT NULL REFERENCES aventura.destino,
    orden_visita integer NOT NULL CHECK (orden_visita > 0),
    PRIMARY KEY (id_paquete, id_destino),
    UNIQUE (id_paquete, orden_visita)
);
CREATE TABLE IF NOT EXISTS aventura.guia (
    id_guia bigint PRIMARY KEY,
    nombre_cif text NOT NULL,
    telefono_cif text NOT NULL,
    correo_cif text NOT NULL,
    dias_habilitados text NOT NULL
);
CREATE TABLE IF NOT EXISTS aventura.salida (
    id_salida bigint PRIMARY KEY,
    id_paquete bigint NOT NULL REFERENCES aventura.paquete,
    id_guia bigint NOT NULL REFERENCES aventura.guia,
    inicio date NOT NULL,
    termino date NOT NULL CHECK (termino >= inicio),
    lugar text NOT NULL CHECK (length(trim(lugar)) > 0),
    cupo_maximo integer NOT NULL CHECK (cupo_maximo > 0),
    estado text NOT NULL,
    entradas_clp bigint NOT NULL CHECK (entradas_clp >= 0),
    gasto_var_clp bigint NOT NULL CHECK (gasto_var_clp >= 0),
    gasto_fijo_clp bigint NOT NULL CHECK (gasto_fijo_clp >= 0),
    pax_previstos integer NOT NULL CHECK (pax_previstos BETWEEN 1 AND cupo_maximo),
    margen_pct numeric NOT NULL CHECK (margen_pct >= 0 AND margen_pct < 100),
    precio_clp bigint NOT NULL CHECK (precio_clp > 0)
);
ALTER TABLE aventura.destino ENABLE ROW LEVEL SECURITY;
ALTER TABLE aventura.paquete ENABLE ROW LEVEL SECURITY;
ALTER TABLE aventura.paquete_destino ENABLE ROW LEVEL SECURITY;
ALTER TABLE aventura.guia ENABLE ROW LEVEL SECURITY;
ALTER TABLE aventura.salida ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON ALL TABLES IN SCHEMA aventura FROM PUBLIC, anon, authenticated;
COMMIT;