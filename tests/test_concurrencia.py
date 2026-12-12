
"""Prueba de concurrencia real sobre una base SQLite aislada."""

import base64
import secrets
import unittest

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier

from cryptography.fernet import Fernet

from aplicacion.servicio_acceso import ServicioAcceso
from aplicacion.servicio_clientes import ServicioClientes
from aplicacion.servicio_reservas import ServicioReservas
from aplicacion.servicio_usuarios import ServicioUsuarios

from dominio.cliente import Cliente
from dominio.pago import Pago
from dominio.reserva import SinCupos, SolicitudReserva
from dominio.usuario import DatosCuenta, Rol

from infraestructura.seguridad import Seguridad

from scripts.datos_ejemplo import generar_datos
from sqlite.conexion_sql import ConexionSQL


def generar_clave():
    """Genera una contraseña temporal sin credenciales fijas."""

    return "A1" + secrets.token_urlsafe(24)


class TestConcurrenciaReservas(unittest.TestCase):

    def test_dos_vendedores_ultimo_cupo(self):
        """Comprueba que dos vendedores no puedan vender el mismo cupo."""

        with TemporaryDirectory() as temporal:

            ruta_bd = Path(temporal) / "pruebas.sqlite3"

            base = ConexionSQL(ruta_bd)
            base.inicializar()

            seguridad = Seguridad(
                Fernet.generate_key(),
                base64.urlsafe_b64encode(
                    secrets.token_bytes(32)
                ),
            )

            acceso_admin = ServicioAcceso(base)

            usuarios = ServicioUsuarios(
                acceso_admin,
                seguridad,
            )

            clave_admin = generar_clave()

            usuarios.crear_superadministrador(
                DatosCuenta(
                    nombre_usuario="admin_temporal",
                    nombre="Administrador Prueba",
                    telefono="+56900000001",
                    correo="admin@example.invalid",
                ),
                clave_admin,
            )

            acceso_admin.iniciar_sesion(
                "admin_temporal",
                clave_admin,
            )

            accesos_vendedores = []

            for numero in (1, 2):

                nombre_usuario = f"vendedor_{numero}"

                clave = generar_clave()

                usuarios.crear_usuario(
                    DatosCuenta(
                        nombre_usuario=nombre_usuario,
                        nombre="Vendedor Prueba",
                        telefono=f"+5690000000{numero + 1}",
                        correo=f"vendedor{numero}@example.invalid",
                    ),
                    Rol.VENDEDOR,
                    clave,
                )

                acceso = ServicioAcceso(
                    ConexionSQL(ruta_bd)
                )

                acceso.iniciar_sesion(
                    nombre_usuario,
                    clave,
                )

                accesos_vendedores.append(acceso)

            creados, salidas = generar_datos(
                base,
                seguridad,
                acceso_admin,
            )

            self.assertTrue(creados)

            salida = next(
                registro
                for registro in salidas
                if registro["cupo_maximo"] == 1
            )

            id_salida = salida["id_salida"]

            clientes = ServicioClientes(
                accesos_vendedores[0],
                seguridad,
            )

            id_cliente = clientes.registrar(
                Cliente(
                    nombre="Cliente",
                    apellido="Prueba",
                    rut="12.345.678-5",
                    telefono="+56900000004",
                    correo="cliente.prueba@gmail.com",
                )
            )

            acceso_admin.cerrar_sesion()

            barrera = Barrier(2, timeout=15)

            def intentar_reserva(numero, acceso):
                """Cotiza y confirma utilizando el servicio real."""

                reservas = ServicioReservas(
                    acceso,
                    seguridad,
                )

                cotizacion = reservas.cotizar(
                    id_salida,
                    1,
                )

                solicitud = SolicitudReserva(
                    id_salida=id_salida,
                    id_cliente=id_cliente,
                    cantidad=1,
                    precio_unit_clp=cotizacion.precio_unit_clp,
                    pago=Pago(
                        monto_clp=cotizacion.total_clp,
                        medio="transferencia",
                    ),
                )

                # Ambos vendedores deben haber cotizado
                # antes de intentar confirmar.
                barrera.wait()

                try:

                    reserva = reservas.confirmar(
                        solicitud
                    )

                    return {
                        "vendedor": numero,
                        "estado": reserva.estado,
                        "codigo": reserva.codigo,
                    }

                except SinCupos:

                    return {
                        "vendedor": numero,
                        "estado": "rechazada_sin_cupos",
                    }

                finally:

                    acceso.cerrar_sesion()

            print("\n--- PRUEBA DE CONCURRENCIA ---")

            with ThreadPoolExecutor(
                max_workers=2
            ) as ejecutor:

                tareas = [
                    ejecutor.submit(
                        intentar_reserva,
                        numero,
                        acceso,
                    )
                    for numero, acceso in enumerate(
                        accesos_vendedores,
                        start=1,
                    )
                ]

                resultados = [
                    tarea.result()
                    for tarea in tareas
                ]

            for resultado in resultados:

                print(
                    f"Vendedor {resultado['vendedor']}: "
                    f"{resultado['estado']}"
                )

            confirmadas = [
                resultado
                for resultado in resultados
                if resultado["estado"] == "confirmada"
            ]

            rechazadas = [
                resultado
                for resultado in resultados
                if resultado["estado"] == "rechazada_sin_cupos"
            ]

            self.assertEqual(
                len(confirmadas),
                1,
                "Debe confirmarse exactamente una reserva.",
            )

            self.assertEqual(
                len(rechazadas),
                1,
                "Debe rechazarse exactamente una reserva.",
            )

            with base.transaccion(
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
                    (id_salida,),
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

            self.assertEqual(total_reservas, 1)
            self.assertEqual(total_pagos, 1)
            self.assertEqual(cupos_vendidos, 1)
            self.assertEqual(total_pagado, 20_000)
            self.assertEqual(total_eventos, 1)
            self.assertEqual(errores_fk, [])
            self.assertEqual(integridad, "ok")

            print("\n--- RESULTADOS EN SQLITE ---")
            print(f"Reservas: {total_reservas}")
            print(f"Pagos: {total_pagos}")
            print(f"Cupos vendidos: {cupos_vendidos}")
            print(f"Total pagado: ${total_pagado} CLP")
            print(f"Eventos registrados: {total_eventos}")
            print(f"Integridad: {integridad}")
            print("Errores de claves foráneas: 0")

            print("\nPrueba de concurrencia superada.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
