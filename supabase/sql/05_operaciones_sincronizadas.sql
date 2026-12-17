
BEGIN;

CREATE TABLE IF NOT EXISTS aventura.operacion_sincronizada (
    codigo text PRIMARY KEY,
    solicitud jsonb NOT NULL,
    respuesta jsonb NOT NULL,
    fecha timestamptz NOT NULL DEFAULT now()
);

ALTER TABLE aventura.operacion_sincronizada
ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON ALL TABLES IN SCHEMA aventura
FROM PUBLIC, anon, authenticated;


-- Verificar que la operación provenga del equipo autorizado.
CREATE OR REPLACE FUNCTION aventura.exigir_equipo(
    p_origen uuid
)
RETURNS void
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = ''
AS $$
DECLARE
    c aventura.configuracion;
BEGIN
    SELECT *
    INTO c
    FROM aventura.configuracion
    WHERE id = 1
    FOR UPDATE;

    IF auth.uid() IS NULL
       OR c.propietario IS DISTINCT FROM auth.uid()
       OR c.origen IS DISTINCT FROM p_origen
       OR NOT coalesce(c.habilitada, false) THEN

        RAISE EXCEPTION USING
            ERRCODE = '42501',
            MESSAGE = 'Operación no autorizada.';

    END IF;
END;
$$;


-- Vincular la instalación local con Supabase.
CREATE OR REPLACE FUNCTION public.av_vincular_equipo(
    p_origen uuid
)
RETURNS jsonb
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = ''
AS $$
DECLARE
    c aventura.configuracion;
BEGIN
    SELECT *
    INTO c
    FROM aventura.configuracion
    WHERE id = 1
    FOR UPDATE;

    IF p_origen IS NULL
       OR auth.uid() IS NULL
       OR c.propietario IS DISTINCT FROM auth.uid()
       OR NOT coalesce(c.habilitada, false)
       OR (c.origen IS NOT NULL AND c.origen <> p_origen) THEN

        RAISE EXCEPTION USING
            ERRCODE = '42501',
            MESSAGE = 'Operación no autorizada.';

    END IF;

    UPDATE aventura.configuracion
    SET origen = p_origen
    WHERE id = 1;

    RETURN jsonb_build_object(
        'vinculado', true,
        'origen', p_origen
    );
END;
$$;


-- Función privada para copiar registros del catálogo.
-- Los identificadores provienen de una lista fija.
-- Los datos se pasan mediante parámetros.
CREATE OR REPLACE FUNCTION aventura.copiar_catalogo(
    p_tabla text,
    p_filas jsonb
)
RETURNS void
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = ''
AS $$
DECLARE
    clave text;
    columnas text;
    cambios text;
BEGIN
    clave := CASE p_tabla
        WHEN 'usuario' THEN 'id_usuario'
        WHEN 'cliente' THEN 'id_cliente'
        WHEN 'destino' THEN 'id_destino'
        WHEN 'guia' THEN 'id_guia'
        WHEN 'paquete' THEN 'id_paquete'
        WHEN 'salida' THEN 'id_salida'
        ELSE NULL
    END;

    IF clave IS NULL
       OR jsonb_typeof(p_filas) IS DISTINCT FROM 'array' THEN

        RAISE EXCEPTION USING
            ERRCODE = '22023',
            MESSAGE = 'Información no válida.';

    END IF;

    SELECT
        string_agg(
            format('%I', a.attname),
            ', ' ORDER BY a.attnum
        ),
        string_agg(
            format('%I = EXCLUDED.%I', a.attname, a.attname),
            ', ' ORDER BY a.attnum
        ) FILTER (WHERE a.attname <> clave)

    INTO columnas, cambios

    FROM pg_catalog.pg_attribute AS a

    WHERE a.attrelid = format(
        'aventura.%I',
        p_tabla
    )::regclass

      AND a.attnum > 0
      AND NOT a.attisdropped;

    EXECUTE format(
        'INSERT INTO aventura.%I (%s) SELECT %s FROM '
        'jsonb_populate_recordset(NULL::aventura.%I, $1) '
        'ON CONFLICT (%I) DO UPDATE SET %s',
        p_tabla,
        columnas,
        columnas,
        p_tabla,
        clave,
        cambios
    ) USING p_filas;
END;
$$;


-- Sincronizar el catálogo local con Supabase.
CREATE OR REPLACE FUNCTION public.av_sincronizar_catalogo(
    p_origen uuid,
    p_datos jsonb
)
RETURNS jsonb
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = ''
AS $$
DECLARE
    tabla text;
BEGIN
    PERFORM aventura.exigir_equipo(p_origen);

    IF jsonb_typeof(p_datos) IS DISTINCT FROM 'object'
       OR octet_length(p_datos::text) > 8000000 THEN

        RAISE EXCEPTION USING
            ERRCODE = '22023',
            MESSAGE = 'Información no válida.';

    END IF;

    FOREACH tabla IN ARRAY ARRAY[
        'usuario',
        'cliente',
        'destino',
        'guia',
        'paquete',
        'salida'
    ] LOOP

        PERFORM aventura.copiar_catalogo(
            tabla,
            p_datos -> tabla
        );

    END LOOP;

    IF jsonb_typeof(p_datos -> 'paquete_destino')
       IS DISTINCT FROM 'array' THEN

        RAISE EXCEPTION USING
            ERRCODE = '22023',
            MESSAGE = 'Información no válida.';

    END IF;

    -- Eliminar únicamente las relaciones ausentes
    -- o cuyo orden de visita haya cambiado.
    DELETE FROM aventura.paquete_destino AS pd
    WHERE NOT EXISTS (
        SELECT 1
        FROM jsonb_populate_recordset(
            NULL::aventura.paquete_destino,
            p_datos -> 'paquete_destino'
        ) AS nuevo

        WHERE nuevo.id_paquete = pd.id_paquete
          AND nuevo.id_destino = pd.id_destino
          AND nuevo.orden_visita = pd.orden_visita
    );

    -- Insertar únicamente las relaciones faltantes.
    INSERT INTO aventura.paquete_destino (
        id_paquete,
        id_destino,
        orden_visita
    )
    SELECT
        nuevo.id_paquete,
        nuevo.id_destino,
        nuevo.orden_visita

    FROM jsonb_populate_recordset(
        NULL::aventura.paquete_destino,
        p_datos -> 'paquete_destino'
    ) AS nuevo

    WHERE NOT EXISTS (
        SELECT 1
        FROM aventura.paquete_destino AS pd
        WHERE pd.id_paquete = nuevo.id_paquete
          AND pd.id_destino = nuevo.id_destino
    );

    -- Impedir que una modificación de capacidad
    -- deje una salida con más reservas que cupos.
    IF EXISTS (
        SELECT 1
        FROM aventura.salida AS s

        WHERE s.cupo_maximo < (
            SELECT COALESCE(
                SUM(
                    r.cantidad_inicial - COALESCE((
                        SELECT SUM(c.cantidad)
                        FROM aventura.cancelacion AS c
                        WHERE c.id_reserva = r.id_reserva
                          AND c.estado = 'aprobada'
                    ), 0)
                ), 0
            )
            FROM aventura.reserva AS r
            JOIN aventura.pago AS p USING (id_reserva)
            WHERE r.id_salida = s.id_salida
        )
    ) THEN

        RAISE EXCEPTION USING
            ERRCODE = '23514',
            MESSAGE = 'No se pudo actualizar el catálogo.';

    END IF;

    RETURN jsonb_build_object(
        'actualizado', true
    );
END;
$$;


-- Confirmar una reserva y su pago en una misma transacción.
CREATE OR REPLACE FUNCTION public.av_confirmar_reserva(
    p_origen uuid,
    p_solicitud jsonb
)
RETURNS jsonb
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = ''
AS $$
DECLARE
    anterior aventura.operacion_sincronizada;
    salida aventura.salida;
    r aventura.reserva;
    p aventura.pago;

    v_codigo text;
    campo text;
    cantidad integer;
    precio bigint;
    monto bigint;

    v_vendedor bigint;
    v_cliente bigint;
    idsalida bigint;
    vendidos bigint;

    motivo text;
    respuesta jsonb;
    mov integer;
BEGIN
    PERFORM aventura.exigir_equipo(p_origen);

    -- Validar estructura y tamaño de la solicitud.
    IF jsonb_typeof(p_solicitud) IS DISTINCT FROM 'object'
       OR octet_length(p_solicitud::text) > 10000 THEN

        RAISE EXCEPTION USING
            ERRCODE = '22023',
            MESSAGE = 'Información no válida.';

    END IF;

    v_codigo := p_solicitud ->> 'codigo';

    IF v_codigo IS NULL
       OR v_codigo !~ '^VA-[0-9A-F]{32}$' THEN

        RAISE EXCEPTION USING
            ERRCODE = '22023',
            MESSAGE = 'Información no válida.';

    END IF;

    -- Evitar duplicar reservas o pagos ante reenvíos.
    SELECT *
    INTO anterior
    FROM aventura.operacion_sincronizada
    WHERE operacion_sincronizada.codigo = v_codigo;

    IF FOUND THEN

        IF anterior.solicitud IS DISTINCT FROM p_solicitud THEN

            RAISE EXCEPTION USING
                ERRCODE = '22023',
                MESSAGE = 'La operación no coincide.';

        END IF;

        RETURN anterior.respuesta;

    END IF;

    -- Validar los campos numéricos obligatorios.
    FOREACH campo IN ARRAY ARRAY[
        'cantidad',
        'precio_unit_clp',
        'monto_clp',
        'id_vendedor',
        'id_cliente',
        'id_salida'
    ] LOOP

        IF jsonb_typeof(p_solicitud -> campo)
           IS DISTINCT FROM 'number'

           OR (p_solicitud ->> campo)
           !~ '^[1-9][0-9]{0,18}$' THEN

            RAISE EXCEPTION USING
                ERRCODE = '22023',
                MESSAGE = 'Información no válida.';

        END IF;

    END LOOP;

    cantidad := (p_solicitud ->> 'cantidad')::integer;
    precio := (p_solicitud ->> 'precio_unit_clp')::bigint;
    monto := (p_solicitud ->> 'monto_clp')::bigint;

    v_vendedor := (p_solicitud ->> 'id_vendedor')::bigint;
    v_cliente := (p_solicitud ->> 'id_cliente')::bigint;
    idsalida := (p_solicitud ->> 'id_salida')::bigint;

    -- Validar medio de pago y campos adicionales.
    IF (p_solicitud ->> 'medio') IS NULL

       OR (p_solicitud ->> 'medio') NOT IN (
           'efectivo',
           'debito',
           'credito',
           'transferencia'
       )

       OR (
           p_solicitud -> 'movilizacion' IS NOT NULL
           AND p_solicitud -> 'movilizacion' NOT IN (
               'null'::jsonb,
               '0'::jsonb,
               '1'::jsonb
           )
       )

       OR (
           jsonb_typeof(p_solicitud -> 'observaciones_cif')
           NOT IN ('null', 'string')
       ) THEN

        RAISE EXCEPTION USING
            ERRCODE = '22023',
            MESSAGE = 'Información no válida.';

    END IF;

    mov := (p_solicitud ->> 'movilizacion')::integer;

    -- Bloquear la salida mientras se comprueba la disponibilidad.
    SELECT *
    INTO salida
    FROM aventura.salida
    WHERE id_salida = idsalida
    FOR UPDATE;

    -- Comprobar autorización del vendedor.
    IF NOT EXISTS (
        SELECT 1
        FROM aventura.usuario
        WHERE id_usuario = v_vendedor
          AND rol = 'vendedor'
          AND activo = 1
    ) THEN

        motivo := 'acceso';

    -- Comprobar existencia del cliente.
    ELSIF NOT EXISTS (
        SELECT 1
        FROM aventura.cliente
        WHERE id_cliente = v_cliente
    ) THEN

        motivo := 'cliente';

    -- Comprobar disponibilidad de la salida y paquete.
    ELSIF salida.id_salida IS NULL
       OR salida.estado <> 'publicada'

       OR salida.inicio <= (
           now() AT TIME ZONE 'America/Santiago'
       )::date

       OR NOT EXISTS (
           SELECT 1
           FROM aventura.paquete
           WHERE id_paquete = salida.id_paquete
             AND activo = 1
       )
       -- RF07. Un recorrido vacío o con destinos retirados no admite ventas.
       OR NOT EXISTS (
           SELECT 1 FROM aventura.paquete_destino AS pd
           WHERE pd.id_paquete = salida.id_paquete
       )
       OR EXISTS (
           SELECT 1 FROM aventura.paquete_destino AS pd
           LEFT JOIN aventura.destino AS d ON d.id_destino = pd.id_destino
           WHERE pd.id_paquete = salida.id_paquete
             AND d.disponible IS DISTINCT FROM 1
       ) THEN

        motivo := 'salida';

    -- Comprobar que el precio no haya cambiado.
    ELSIF precio <> salida.precio_clp THEN

        motivo := 'precio';

    -- Comprobar el monto del pago.
    ELSIF monto::numeric <> precio::numeric * cantidad THEN

        motivo := 'pago';

    ELSE

        -- Calcular cupos utilizados descontando cancelaciones.
        SELECT COALESCE(
            SUM(
                r1.cantidad_inicial - COALESCE((
                    SELECT SUM(c.cantidad)
                    FROM aventura.cancelacion AS c
                    WHERE c.id_reserva = r1.id_reserva
                      AND c.estado = 'aprobada'
                ), 0)
            ), 0
        )
        INTO vendidos
        FROM aventura.reserva AS r1
        JOIN aventura.pago AS p1 USING (id_reserva)
        WHERE r1.id_salida = idsalida;

        IF cantidad > salida.cupo_maximo - vendidos THEN

            motivo := 'cupos';

        END IF;

    END IF;

    -- Si no se cumplen las condiciones, solicitar revisión.
    IF motivo IS NOT NULL THEN

        respuesta := jsonb_build_object(
            'codigo', v_codigo,
            'estado', 'requiere_revision',
            'motivo', motivo
        );

    ELSE

        -- Registrar la reserva.
        INSERT INTO aventura.reserva (
            id_salida,
            id_cliente,
            id_vendedor,
            codigo,
            cantidad_inicial,
            precio_unit_clp,
            estado,
            observaciones_cif,
            movilizacion
        )
        VALUES (
            idsalida,
            v_cliente,
            v_vendedor,
            v_codigo,
            cantidad,
            precio,
            'confirmada',
            p_solicitud ->> 'observaciones_cif',
            mov
        )
        RETURNING * INTO r;

        -- Registrar el pago asociado.
        INSERT INTO aventura.pago (
            id_reserva,
            monto_clp,
            medio
        )
        VALUES (
            r.id_reserva,
            monto,
            p_solicitud ->> 'medio'
        )
        RETURNING * INTO p;

        respuesta := jsonb_build_object(
            'codigo', v_codigo,
            'estado', 'confirmada',
            'reserva', to_jsonb(r),
            'pago', to_jsonb(p)
        );

    END IF;

    -- Guardar el resultado para garantizar idempotencia.
    INSERT INTO aventura.operacion_sincronizada
    VALUES (
        v_codigo,
        p_solicitud,
        respuesta,
        now()
    );

    RETURN respuesta;
END;
$$;


-- Restringir el acceso directo a las funciones privadas.
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA aventura
FROM PUBLIC, anon, authenticated;


-- Revocar permisos de ejecución predeterminados.
REVOKE ALL ON FUNCTION public.av_vincular_equipo(uuid)
FROM PUBLIC, anon, authenticated;

REVOKE ALL ON FUNCTION public.av_sincronizar_catalogo(uuid, jsonb)
FROM PUBLIC, anon, authenticated;

REVOKE ALL ON FUNCTION public.av_confirmar_reserva(uuid, jsonb)
FROM PUBLIC, anon, authenticated;


-- Autorizar únicamente a usuarios autenticados.
-- Cada función verifica además el equipo autorizado.
GRANT EXECUTE ON FUNCTION public.av_vincular_equipo(uuid)
TO authenticated;

GRANT EXECUTE ON FUNCTION public.av_sincronizar_catalogo(uuid, jsonb)
TO authenticated;

GRANT EXECUTE ON FUNCTION public.av_confirmar_reserva(uuid, jsonb)
TO authenticated;


-- Actualizar la caché de esquema de PostgREST.
NOTIFY pgrst, 'reload schema';

COMMIT;
