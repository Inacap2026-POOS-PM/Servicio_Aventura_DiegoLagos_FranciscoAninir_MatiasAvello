"""H14 con SQLite temporal y respuestas controladas. No utiliza red."""

import json
from unittest.mock import Mock

from aplicacion.servicio_reservas_remotas import ServicioReservasRemotas
from dominio.cliente import Cliente
from dominio.pago import Pago
from dominio.reserva import SolicitudReserva
from infraestructura.sincronizador_supabase import SincronizadorSupabase
from scripts.datos_ejemplo import generar_datos
from tests.base_agencia import BaseAgencia


class TestSolicitudes(BaseAgencia):

    def setUp(self):
        super().setUp()

        _, salidas = generar_datos(
            self.base,
            self.seguridad,
            self.acceso
        )

        self.cambiar_rol()

        cliente = self.clientes.registrar(
            Cliente(
                "Ana",
                "Prueba",
                "12345678-5",
                "+56900000000",
                "ana@example.invalid"
            )
        )

        self.sync = SincronizadorSupabase(
            self.base,
            self.seguridad,
            Mock()
        )

        with self.base.transaccion() as con:
            con.execute(
                "UPDATE configuracion_sincronizacion SET vinculada=1"
            )

        self.servicio = ServicioReservasRemotas(
            self.acceso,
            self.seguridad,
            self.sync
        )

        self.salida = next(
            f["id_salida"]
            for f in salidas
            if f["cupo_maximo"] == 1
        )

        self.datos = SolicitudReserva(
            self.salida,
            cliente,
            1,
            20000,
            Pago(20000, "debito")
        )

        self.codigo = self.datos.codigo

        self.servicio.confirmar(self.datos)

        with self.base.transaccion(False) as con:
            fila = self.sync.repo.solicitud(con, self.codigo)

            self.enviada = json.loads(
                self.seguridad.descifrar(fila["solicitud_cif"])
            )

    def cantidades(self):
        """Obtiene las cantidades de solicitudes, reservas y pagos."""

        with self.base.transaccion(False) as con:
            return tuple(
                con.execute("""
                    SELECT
                        (SELECT count(*) FROM solicitud_remota),
                        (SELECT count(*) FROM reserva),
                        (SELECT count(*) FROM pago)
                """).fetchone()
            )

    def test_pendiente_y_revision_no_ocupan_cupo(self):
        """Verifica que una solicitud pendiente no descuente cupos."""

        self.assertEqual(
            self.servicio.confirmar(self.datos).estado,
            "pendiente"
        )

        self.assertEqual(self.cantidades(), (1, 0, 0))

        self.sync._aplicar(
            self.enviada,
            {
                "codigo": self.codigo,
                "estado": "requiere_revision"
            }
        )

        self.assertEqual(
            self.servicio.listar_solicitudes()[0]["estado"],
            "requiere_revision"
        )

        self.assertEqual(
            self.servicio.cotizar(
                self.salida,
                1
            ).cupos_disponibles,
            1
        )

        self.assertEqual(self.cantidades(), (1, 0, 0))

    def test_repetir_respuesta_no_duplica_pago_local(self):
        """Verifica la idempotencia de la confirmación local."""

        fecha = "2026-12-15T12:00:00+00:00"

        reserva = {
            k: self.enviada[k]
            for k in (
                "codigo",
                "id_cliente",
                "id_vendedor",
                "id_salida",
                "precio_unit_clp",
                "movilizacion",
                "observaciones_cif"
            )
        }

        reserva.update(
            id_reserva=1,
            cantidad_inicial=1,
            estado="confirmada",
            fecha=fecha
        )

        pago = dict(
            id_pago=1,
            id_reserva=1,
            fecha=fecha,
            monto_clp=20000,
            medio="debito"
        )

        respuesta = dict(
            codigo=self.codigo,
            estado="confirmada",
            pago=pago,
            reserva=reserva
        )

        for _ in range(2):
            self.sync._aplicar(self.enviada, respuesta)

        self.assertEqual(
            self.servicio.listar_solicitudes()[0]["estado"],
            "confirmada"
        )

        self.assertEqual(self.cantidades(), (1, 1, 1))

    def test_solicitud_pendiente_almacenada_cifrada(self):
        """Verifica el cifrado y recuperación de una solicitud pendiente."""

        with self.base.transaccion(False) as con:
            fila = self.sync.repo.solicitud(con, self.codigo)

            self.assertIsNotNone(fila)

            contenido_cifrado = fila["solicitud_cif"]

        # Verificar que exista contenido almacenado.
        self.assertTrue(contenido_cifrado)

        # Comprobar que el contenido almacenado no sea JSON legible.
        with self.assertRaises((ValueError, UnicodeDecodeError)):
            json.loads(contenido_cifrado)

        # Recuperar la solicitud mediante el servicio de seguridad.
        contenido_recuperado = json.loads(
            self.seguridad.descifrar(contenido_cifrado)
        )

        # Verificar la correspondencia con la solicitud original.
        self.assertTrue(
            contenido_recuperado["codigo"] == self.codigo
        )

        self.assertTrue(
            contenido_recuperado["id_salida"] == self.salida
        )

        # Comprobar que la solicitud continúe pendiente.
        self.assertEqual(
            self.servicio.listar_solicitudes()[0]["estado"],
            "pendiente"
        )

        # Verificar que no se hayan generado reservas ni pagos.
        self.assertEqual(self.cantidades(), (1, 0, 0))

        # Verificar que el cupo permanezca disponible.
        self.assertEqual(
            self.servicio.cotizar(
                self.salida,
                1
            ).cupos_disponibles,
            1
        )