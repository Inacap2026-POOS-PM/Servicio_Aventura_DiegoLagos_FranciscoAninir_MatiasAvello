
"""Consultas SQL fijas y parametrizadas para los repositorios locales."""

from collections.abc import Mapping
from datetime import datetime, timezone

from dominio.errores import DatosInvalidos


# Cada entrada contiene: claves, SELECT, INSERT,
# campos obligatorios y valores opcionales.

CONSULTAS = {
    "cliente": (
        ("id_cliente",),
        "SELECT * FROM cliente WHERE id_cliente = ?",
        """INSERT INTO cliente (
            id_cliente, nombre_cif, apellido_cif,
            rut_cif, rut_idx, telefono_cif,
            telefono_idx, correo_cif
        ) VALUES (
            :id_cliente, :nombre_cif, :apellido_cif,
            :rut_cif, :rut_idx, :telefono_cif,
            :telefono_idx, :correo_cif
        )""",
        "nombre_cif apellido_cif rut_cif rut_idx telefono_cif telefono_idx correo_cif",
        {"id_cliente": None},
    ),

    "destino": (
        ("id_destino",),
        "SELECT * FROM destino WHERE id_destino = ?",
        """INSERT INTO destino (
            id_destino, nombre, descripcion,
            ubicacion, disponible, entrada_clp
        ) VALUES (
            :id_destino, :nombre, :descripcion,
            :ubicacion, :disponible, :entrada_clp
        )""",
        "nombre descripcion ubicacion entrada_clp",
        {
            "id_destino": None,
            "disponible": 1
        },
    ),

    "paquete": (
        ("id_paquete",),
        "SELECT * FROM paquete WHERE id_paquete = ?",
        """INSERT INTO paquete (
            id_paquete, nombre, descripcion, activo
        ) VALUES (
            :id_paquete, :nombre, :descripcion, :activo
        )""",
        "nombre descripcion",
        {
            "id_paquete": None,
            "activo": 1
        },
    ),

    "paquete_destino": (
        ("id_paquete", "id_destino"),
        """SELECT * FROM paquete_destino
        WHERE id_paquete = ? AND id_destino = ?""",
        """INSERT INTO paquete_destino (
            id_paquete, id_destino, orden_visita
        ) VALUES (
            :id_paquete, :id_destino, :orden_visita
        )""",
        "id_paquete id_destino orden_visita",
        {},
    ),

    "guia": (
        ("id_guia",),
        "SELECT * FROM guia WHERE id_guia = ?",
        """INSERT INTO guia (
            id_guia, nombre_cif, telefono_cif,
            correo_cif, dias_habilitados
        ) VALUES (
            :id_guia, :nombre_cif, :telefono_cif,
            :correo_cif, :dias_habilitados
        )""",
        "nombre_cif telefono_cif correo_cif dias_habilitados",
        {"id_guia": None},
    ),

    "salida": (
        ("id_salida",),
        "SELECT * FROM salida WHERE id_salida = ?",
        """INSERT INTO salida (
            id_salida, id_paquete, id_guia,
            inicio, termino, lugar, cupo_maximo,
            estado, entradas_clp, gasto_var_clp,
            gasto_fijo_clp, pax_previstos,
            margen_pct, precio_clp
        ) VALUES (
            :id_salida, :id_paquete, :id_guia,
            :inicio, :termino, :lugar, :cupo_maximo,
            :estado, :entradas_clp, :gasto_var_clp,
            :gasto_fijo_clp, :pax_previstos,
            :margen_pct, :precio_clp
        )""",
        "id_paquete id_guia inicio termino lugar cupo_maximo estado entradas_clp gasto_var_clp gasto_fijo_clp pax_previstos margen_pct precio_clp",
        {"id_salida": None},
    ),

    "reserva": (
        ("id_reserva",),
        "SELECT * FROM reserva WHERE id_reserva = ?",
        """INSERT INTO reserva (
            id_reserva, id_salida, id_cliente,
            id_vendedor, codigo, cantidad_inicial,
            fecha, precio_unit_clp, estado,
            observaciones_cif, movilizacion
        ) VALUES (
            :id_reserva, :id_salida, :id_cliente,
            :id_vendedor, :codigo, :cantidad_inicial,
            :fecha, :precio_unit_clp, :estado,
            :observaciones_cif, :movilizacion
        )""",
        "id_salida id_cliente id_vendedor codigo cantidad_inicial precio_unit_clp estado",
        {
            "id_reserva": None,
            "fecha": None,
            "observaciones_cif": None,
            "movilizacion": None
        },
    ),

    "pago": (
        ("id_pago",),
        "SELECT * FROM pago WHERE id_pago = ?",
        """INSERT INTO pago (
            id_pago, id_reserva, monto_clp, medio, fecha
        ) VALUES (
            :id_pago, :id_reserva, :monto_clp, :medio, :fecha
        )""",
        "id_reserva monto_clp medio",
        {
            "id_pago": None,
            "fecha": None
        },
    ),

    "cancelacion": (
        ("id_cancelacion",),
        "SELECT * FROM cancelacion WHERE id_cancelacion = ?",
        """INSERT INTO cancelacion (
            id_cancelacion, id_reserva, solicitado_por,
            resuelto_por, cantidad, tipo, estado,
            motivo_cif, fecha
        ) VALUES (
            :id_cancelacion, :id_reserva, :solicitado_por,
            :resuelto_por, :cantidad, :tipo, :estado,
            :motivo_cif, :fecha
        )""",
        "id_reserva solicitado_por cantidad tipo estado motivo_cif",
        {
            "id_cancelacion": None,
            "resuelto_por": None,
            "fecha": None
        },
    ),

    "devolucion": (
        ("id_devolucion",),
        "SELECT * FROM devolucion WHERE id_devolucion = ?",
        """INSERT INTO devolucion (
            id_devolucion, id_cancelacion, id_pago,
            monto_clp, fecha
        ) VALUES (
            :id_devolucion, :id_cancelacion, :id_pago,
            :monto_clp, :fecha
        )""",
        "id_cancelacion id_pago monto_clp",
        {
            "id_devolucion": None,
            "fecha": None
        },
    ),

    "operacion_sincronizada": (
        ("id_evento",),
        """SELECT * FROM operacion_sincronizada
        WHERE id_evento = ?""",
        """INSERT INTO operacion_sincronizada (
            id_evento, tipo, datos_json,
            fecha, estado, intentos
        ) VALUES (
            :id_evento, :tipo, :datos_json,
            :fecha, :estado, :intentos
        )""",
        "id_evento tipo datos_json",
        {
            "fecha": None,
            "estado": "pendiente",
            "intentos": 0
        },
    ),
}


class RepositorioBase:
    """Ejecuta consultas predefinidas dentro de una transacción existente."""

    def __init__(self, tabla, *claves):

        if not isinstance(tabla, str) or tabla not in CONSULTAS:
            raise ValueError("Repositorio no registrado.")

        claves_validas, seleccionar, insertar, campos, opcionales = CONSULTAS[tabla]

        if claves != claves_validas:
            raise ValueError("Claves del repositorio incorrectas.")

        self.tabla = tabla
        self.claves = claves
        self._seleccionar = seleccionar
        self._insertar = insertar
        self._obligatorios = frozenset(campos.split())
        self._opcionales = dict(opcionales)

    def obtener(self, con, *valores):

        if len(valores) != len(self.claves):
            raise DatosInvalidos(
                "La identificación del registro es incorrecta."
            )

        return con.execute(
            self._seleccionar,
            valores
        ).fetchone()

    def insertar(self, con, datos):

        if not isinstance(datos, Mapping):
            raise DatosInvalidos(
                "La información del registro es incorrecta."
            )

        campos = set(datos)

        permitidos = (
            self._obligatorios | self._opcionales.keys()
        )

        if not self._obligatorios <= campos or not campos <= permitidos:
            raise DatosInvalidos(
                "Revisa los campos del registro."
            )

        parametros = self._opcionales.copy()

        if "fecha" in parametros and "fecha" not in datos:
            parametros["fecha"] = datetime.now(
                timezone.utc
            ).strftime("%Y-%m-%d %H:%M:%S")

        parametros.update(datos)

        return con.execute(
            self._insertar,
            parametros
        ).lastrowid
