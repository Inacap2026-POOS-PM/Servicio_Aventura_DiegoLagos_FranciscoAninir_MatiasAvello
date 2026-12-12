
"""Prueba de atomicidad y rollback de reservas y pagos."""

import base64
import secrets
import sqlite3
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory

from cryptography.fernet import Fernet

from aplicacion.servicio_acceso import ServicioAcceso
from aplicacion.servicio_clientes import ServicioClientes
from aplicacion.servicio_reservas import ServicioReservas
from aplicacion.servicio_usuarios import ServicioUsuarios

from dominio.cliente import Cliente
from dominio.errores import Conflicto
from dominio.pago import Pago
from dominio.reserva import SolicitudReserva
from dominio.usuario import DatosCuenta, Rol

from infraestructura.seguridad import Seguridad

from scripts.datos_ejemplo import generar_datos
from sqlite.conexion_sql import ConexionSQL


class TestRollbackReservas(unittest.TestCase):

    def test_fallo_durante_registro_pago(self):
        """Comprueba que un fallo en el pago revierta la reserva."""

        with TemporaryDirectory() as temporal:

            ruta_bd = Path(temporal) / "rollback.sqlite3"

            base = ConexionSQL(ruta_bd)
            base.inicializar()

            seguridad = Seguridad(
                Fernet.generate_key(),
                base64.urlsafe_b64encode(
                    secrets.token_bytes(32)
                ),
            )

            acceso = ServicioAcceso(base)

            usuarios = ServicioUsuarios(
                acceso,
                seguridad,
            )

            clave_admin = "A1" + secrets.token_urlsafe(24)

            usuarios.crear_superadministrador(
                DatosCuenta(
                    nombre_usuario="admin_temporal",
                    nombre="Administrador Prueba",
                    telefono="+56900000001",
                    correo="admin@example.invalid",
                ),
                clave_admin,
            )

            acceso.iniciar_sesion(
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
                base,
                seguridad,
                acceso,
            )

            self.assertTrue(creados)

            salida = next(
                registro
                for registro in salidas
                if registro["cupo_maximo"] == 1
            )

            acceso.cerrar_sesion()

            acceso.iniciar_sesion(
                "vendedor_temporal",
                clave_vendedor,
            )

            clientes = ServicioClientes(
                acceso,
                seguridad,
            )

            id_cliente = clientes.registrar(
                Cliente(
                    nombre="Cliente",
                    apellido="Prueba",
                    rut="12.345.678-5",
                    telefono="+56900000003",
                    correo="cliente.prueba@gmail.com",
                )
            )

            reservas = ServicioReservas(
                acceso,
                seguridad,
            )

            cotizacion = reservas.cotizar(
                salida["id_salida"],
                1,
            )

            solicitud = SolicitudReserva(
                id_salida=salida["id_salida"],
                id_cliente=id_cliente,
                cantidad=1,
                precio_unit_clp=cotizacion.precio_unit_clp,
                pago=Pago(
                    monto_clp=cotizacion.total_clp,
                    medio="transferencia",
                ),
            )

            # Provocar un fallo controlado en SQLite.
            # Solo afecta a la base temporal de esta prueba.

            with base.transaccion() as con:

                con.execute(
                    """
                    CREATE TRIGGER prueba_fallo_pago
                    BEFORE INSERT ON pago
                    FOR EACH ROW
                    WHEN EXISTS (
                        SELECT 1
                        FROM reserva
                        WHERE id_reserva = NEW.id_reserva
                    )
                    BEGIN
                        SELECT RAISE(
                            ABORT,
                            'fallo_controlado_pago'
                        );
                    END;
                    """
                )

            print("\n--- PRUEBA DE ROLLBACK ---")

            with self.assertRaises(Conflicto) as error:

                reservas.confirmar(solicitud)

            self.assertIsInstance(
                error.exception.__cause__,
                sqlite3.IntegrityError,
            )

            self.assertEqual(
                str(error.exception.__cause__),
                "fallo_controlado_pago",
            )

            print("Fallo durante el pago: detectado.")

            # Comprobar el resultado real en SQLite.

            with base.transaccion(
                escritura=False
            ) as con:

                total_reservas = con.execute(
                    "SELECT COUNT(*) FROM reserva"
                ).fetchone()[0]

                total_pagos = con.execute(
                    "SELECT COUNT(*) FROM pago"
                ).fetchone()[0]

                total_eventos = con.execute(
                    "SELECT COUNT(*) FROM operacion_sincronizada"
                ).fetchone()[0]

                integridad = con.execute(
                    "PRAGMA integrity_check"
                ).fetchone()[0]

                errores_fk = con.execute(
                    "PRAGMA foreign_key_check"
                ).fetchall()

            disponibilidad = reservas.cotizar(
                salida["id_salida"],
                1,
            )

            self.assertEqual(total_reservas, 0)
            self.assertEqual(total_pagos, 0)
            self.assertEqual(total_eventos, 0)
            self.assertEqual(integridad, "ok")
            self.assertEqual(errores_fk, [])

            self.assertEqual(
                disponibilidad.cupos_disponibles,
                1,
            )

            print("\n--- RESULTADOS DEL ROLLBACK ---")
            print(f"Reservas: {total_reservas}")
            print(f"Pagos: {total_pagos}")
            print(f"Eventos: {total_eventos}")

            print(
                "Cupos disponibles: "
                f"{disponibilidad.cupos_disponibles}"
            )

            print(f"Integridad: {integridad}")
            print("Errores de claves foráneas: 0")

            # Retirar el fallo y comprobar la recuperación.

            with base.transaccion() as con:

                con.execute(
                    "DROP TRIGGER prueba_fallo_pago"
                )

            reserva = reservas.confirmar(solicitud)

            self.assertEqual(
                reserva.estado,
                "confirmada",
            )

            with base.transaccion(False) as con:

                self.assertEqual(
                    con.execute(
                        "SELECT COUNT(*) FROM reserva"
                    ).fetchone()[0],
                    1,
                )

                self.assertEqual(
                    con.execute(
                        "SELECT COUNT(*) FROM pago"
                    ).fetchone()[0],
                    1,
                )

                self.assertEqual(
                    con.execute(
                        "SELECT COUNT(*) FROM operacion_sincronizada"
                    ).fetchone()[0],
                    1,
                )

            acceso.cerrar_sesion()

            print("\nRecuperación después del fallo: correcta.")
            print("Prueba de rollback superada.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
