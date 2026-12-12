-- Ejecutar SOLO en el SQL Editor del propietario del proyecto.
-- Primero crear una cuenta en Authentication > Users > Add user.
-- Sustituir el UUID de ejemplo por el ID de ESA cuenta (no su contraseña).
-- No modificar este archivo con datos reales para subirlo a GitHub.
-- La segunda ejecución no sustituye al propietario ni al equipo existente.
-- Descomentar cuando se haya sustituido el UUID:

-- INSERT INTO aventura.configuracion (id, propietario)
-- VALUES (1, 'UUID_DE_LA_CUENTA_DE_SINCRONIZACION'::uuid)
-- ON CONFLICT (id) DO NOTHING;