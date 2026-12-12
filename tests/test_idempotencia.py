
"""Pruebas de idempotencia e integridad de reservas y pagos."""

import base64
import secrets
import unittest

from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from cryptography.fernet import Fernet

from aplicacion.servicio_acceso import ServicioAcceso
from aplicacion.servicio_clientes import ServicioClientes
from aplicacion.servicio_reservas import ServicioReservas
from aplicacion.servicio_usuarios import ServicioUsuarios

from dominio.cliente import Cliente
from dominio.errores import Conflicto

from dominio.pago import (
    Pago,
    PagoIncompleto,
)

from dominio.reserva import (
    SinCupos,
    SolicitudReserva,
)

from dominio.usuario import DatosCuenta, Rol

from infraestructura.seguridad import Seguridad

from scripts.datos_ejemplo import generar_datos
from sqlite.conexion_sql import ConexionSQL


class TestIdempotenciaReservas(unittest.TestCase):

    def setUp(self):
        """Prepara una instalación temporal e independiente."""

        temporal = TemporaryDirectory()

        self.addCleanup(temporal.cleanup)

        ruta_bd = (
            Path(temporal.name)
            / "idempotencia.sqlite3"
        )

        self.base = ConexionSQL(ruta_bd)
        self.base.inicializar()

        self.seguridad = Seguridad(
            Fernet.generate_key(),
            base64.urlsafe_b64encode(
                secrets.token_bytes(32)
            ),
        )

        self.acceso = ServicioAcceso(
            self.base
        )

        self.addCleanup(
            self.acceso.cerrar_sesion
        )

        usuarios = ServicioUsuarios(
            self.acceso,
            self.seguridad,
        )

        clave_admin = (
            "A1" + secrets.token_urlsafe(24)
        )

        usuarios.crear_superadministrador(
            DatosCuenta(
                nombre_usuario="admin_temporal",
                nombre="Administrador Prueba",
                telefono="+56900000001",
                correo="admin@example.invalid",
            ),
            clave_admin,
        )

        self.acceso.iniciar_sesion(
            "admin_temporal",
            clave_admin,
        )

        clave_vendedor = (
            "A1" + secrets.token_urlsafe(24)
        )

        usuarios.crear_usuario(
            DatosCuenta(
                nombre_usuario="vendedor_temporal",
                nombre="Vendedor Prueba",
                telefono="+56900000002",
                correo="vendedor@example.invalid",
            ),
            Rol.VENDEDOR,
            clave_vendedor,
        )

        creados, salidas = generar_datos(
            self.base,
            self.seguridad,
            self.acceso,
        )

        self.assertTrue(creados)

        self.salida = next(
            registro
            for registro in salidas
            if registro["cupo_maximo"] == 1
        )

        self.acceso.cerrar_sesion()

        self.acceso.iniciar_sesion(
            "vendedor_temporal",
            clave_vendedor,
        )

        clientes = ServicioClientes(
            self.acceso,
            self.seguridad,
        )

        self.id_cliente = clientes.registrar(
            Cliente(
                nombre="Cliente",
                apellido="Prueba",
                rut="12.345.678-5",
                telefono="+56900000003",
                correo="cliente.prueba@gmail.com",
            )
        )

        self.reservas = ServicioReservas(
            self.acceso,
            self.seguridad,
        )

    def consultar_registros(self):
        """Consulta los resultados reales almacenados en SQLite."""

        with self.base.transaccion(
            escritura=False
        ) as con:

            total_reservas = con.execute(
                "SELECT COUNT(*) FROM reserva"
            ).fetchone()[0]

            total_pagos = con.execute(
                "SELECT COUNT(*) FROM pago"
            ).fetchone()[0]

            cupos_vendidos = con.execute(
                """
                SELECT COALESCE(
                    SUM(cantidad_inicial), 0
                )
                FROM reserva
                WHERE id_salida = ?
                """,
                (self.salida["id_salida"],),
            ).fetchone()[0]

            total_pagado = con.execute(
                """
                SELECT COALESCE(
                    SUM(monto_clp), 0
                )
                FROM pago
                """
            ).fetchone()[0]

            total_eventos = con.execute(
                """
                SELECT COUNT(*)
                FROM operacion_sincronizada
                """
            ).fetchone()[0]

            errores_fk = con.execute(
                "PRAGMA foreign_key_check"
            ).fetchall()

            integridad = con.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

        self.assertEqual(errores_fk, [])
        self.assertEqual(integridad, "ok")

        return {
            "reservas": total_reservas,
            "pagos": total_pagos,
            "cupos": cupos_vendidos,
            "total": total_pagado,
            "eventos": total_eventos,
            "integridad": integridad,
            "errores_fk": len(errores_fk),
        }

    def comprobar_registros(self):
        """Comprueba que exista una única operación confirmada."""

        resultados = self.consultar_registros()

        self.assertEqual(
            resultados["reservas"],
            1,
        )

        self.assertEqual(
            resultados["pagos"],
            1,
        )

        self.assertEqual(
            resultados["cupos"],
            1,
        )

        self.assertEqual(
            resultados["total"],
            20_000,
        )

        self.assertEqual(
            resultados["eventos"],
            1,
        )

        return resultados

    def test_reintentos_de_la_misma_reserva(self):
        """Comprueba que los reintentos no dupliquen operaciones."""

        cotizacion = self.reservas.cotizar(
            self.salida["id_salida"],
            1,
        )

        solicitud = SolicitudReserva(
            id_salida=self.salida["id_salida"],
            id_cliente=self.id_cliente,
            cantidad=1,
            precio_unit_clp=cotizacion.precio_unit_clp,
            pago=Pago(
                monto_clp=cotizacion.total_clp,
                medio="transferencia",
            ),
            observaciones="Prueba de idempotencia",
        )

        print("\n--- PRUEBA DE IDEMPOTENCIA ---")

        primera = self.reservas.confirmar(
            solicitud
        )

        self.assertEqual(
            primera.estado,
            "confirmada",
        )

        self.assertEqual(
            primera.codigo,
            solicitud.codigo,
        )

        print(
            f"Primer envío: {primera.estado}"
        )

        self.comprobar_registros()

        # Reintentar utilizando exactamente
        # la misma solicitud y código.

        for intento in range(2, 6):

            resultado = self.reservas.confirmar(
                solicitud
            )

            self.assertEqual(
                resultado.estado,
                "confirmada",
            )

            self.assertEqual(
                resultado.id_reserva,
                primera.id_reserva,
            )

            self.assertEqual(
                resultado.codigo,
                primera.codigo,
            )

            self.assertEqual(
                resultado,
                primera,
            )

            self.comprobar_registros()

            print(
                f"Envío {intento}: "
                "misma reserva recuperada."
            )

        # Intentar reutilizar el mismo código
        # modificando los datos originales.

        modificada = replace(
            solicitud,
            pago=Pago(
                monto_clp=cotizacion.total_clp,
                medio="efectivo",
            ),
        )

        with self.assertRaises(Conflicto) as error:

            self.reservas.confirmar(
                modificada
            )

        self.assertNotIsInstance(
            error.exception,
            SinCupos,
        )

        print(
            "\nMismo código con datos diferentes: "
            "rechazado correctamente."
        )

        self.comprobar_registros()

        # Crear una nueva solicitud válida,
        # pero con un código diferente.

        nueva = SolicitudReserva(
            id_salida=solicitud.id_salida,
            id_cliente=solicitud.id_cliente,
            cantidad=solicitud.cantidad,
            precio_unit_clp=solicitud.precio_unit_clp,
            pago=solicitud.pago,
            observaciones=solicitud.observaciones,
        )

        self.assertNotEqual(
            nueva.codigo,
            solicitud.codigo,
        )

        with self.assertRaises(SinCupos):

            self.reservas.confirmar(nueva)

        print(
            "Nueva reserva con otro código: "
            "rechazada por falta de cupos."
        )

        resultados = self.comprobar_registros()

        print("\n--- RESULTADOS EN SQLITE ---")

        print(
            f"Reservas: {resultados['reservas']}"
        )

        print(
            f"Pagos: {resultados['pagos']}"
        )

        print(
            f"Cupos vendidos: {resultados['cupos']}"
        )

        print(
            f"Total pagado: ${resultados['total']} CLP"
        )

        print(
            f"Eventos registrados: {resultados['eventos']}"
        )

        print(
            f"Integridad: {resultados['integridad']}"
        )

        print(
            "Errores de claves foráneas: "
            f"{resultados['errores_fk']}"
        )

        print("\nPrueba de idempotencia superada.")

    def test_rechazo_pago_incorrecto(self):
        """Comprueba que un importe incorrecto no genere una venta."""

        print("\n--- VALIDACIÓN DE PAGOS ---")

        cotizacion = self.reservas.cotizar(
            self.salida["id_salida"],
            1,
        )

        for monto in (
            cotizacion.total_clp - 1,
            cotizacion.total_clp + 1,
        ):

            with self.subTest(monto=monto):

                solicitud = SolicitudReserva(
                    id_salida=self.salida["id_salida"],
                    id_cliente=self.id_cliente,
                    cantidad=1,
                    precio_unit_clp=cotizacion.precio_unit_clp,
                    pago=Pago(
                        monto_clp=monto,
                        medio="transferencia",
                    ),
                )

                with self.assertRaises(PagoIncompleto):

                    self.reservas.confirmar(
                        solicitud
                    )

                resultados = (
                    self.consultar_registros()
                )

                self.assertEqual(
                    resultados["reservas"],
                    0,
                )

                self.assertEqual(
                    resultados["pagos"],
                    0,
                )

                self.assertEqual(
                    resultados["cupos"],
                    0,
                )

                self.assertEqual(
                    resultados["total"],
                    0,
                )

                self.assertEqual(
                    resultados["eventos"],
                    0,
                )

                disponibilidad = self.reservas.cotizar(
                    self.salida["id_salida"],
                    1,
                )

                self.assertEqual(
                    disponibilidad.cupos_disponibles,
                    1,
                )

                print(
                    f"Importe incorrecto ${monto}: "
                    "rechazado correctamente."
                )

        print("No se registraron reservas ni pagos.")
        print("No se descontaron cupos.")
        print("Prueba de validación de pagos superada.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
