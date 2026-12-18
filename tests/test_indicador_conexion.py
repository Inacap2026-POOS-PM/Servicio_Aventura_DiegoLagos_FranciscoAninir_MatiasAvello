"""Pruebas aisladas sin credenciales, red ni pantalla."""
import sqlite3
import unittest
from contextlib import nullcontext
from unittest.mock import Mock

import httpx

from dominio.errores import ErrorHTTP
from infraestructura.conexion_supabase import ConexionSupabase
from infraestructura.sincronizador_supabase import SincronizadorSupabase
from presentacion.indicador_conexion import indicador


class PruebaIndicador(unittest.TestCase):
    def setUp(self):
        self.t = 1000
        con = self.con = sqlite3.connect(":memory:")
        con.row_factory = sqlite3.Row
        self.addCleanup(con.close)
        base = Mock()
        base.transaccion.side_effect = lambda *args: nullcontext(con)
        self.remoto = Mock(url="https://ejemplo.supabase.co")
        self.remoto.ejecutar_rpc.return_value = {"actualizado": True}
        self.remoto.comprobar_disponibilidad.return_value = ("disponible", 0)
        self.sync = SincronizadorSupabase(base, Mock(), self.remoto, lambda: self.t)
        self.sync.repo.catalogo = Mock(return_value={"usuario": []})
        self.sync._token = "doble"
        self.sync._vence = 9999
        con.execute("UPDATE configuracion_sincronizacion SET vinculada=1, proyecto=?",
                    (self.remoto.url,))

    def test_local(self):
        self.assertEqual(indicador(None)[0], "Modo local")

    def test_sin_vincular(self):
        self.con.execute("UPDATE configuracion_sincronizacion SET vinculada=0")
        self.sync.sincronizar()
        self.sync._revisar_indicador()
        self.remoto.comprobar_disponibilidad.assert_not_called()
        self.assertEqual(indicador(self.sync)[0], "Sin vincular")

    def test_sondeo_sin_escrituras(self):
        self.assertTrue(self.sync.sincronizar())
        self.t += 14
        self.sync._revisar_indicador()
        self.remoto.comprobar_disponibilidad.assert_not_called()
        self.t += 1
        self.remoto.comprobar_disponibilidad.return_value = ("sin_conexion", 0)
        self.sync._revisar_indicador()
        self.assertEqual(indicador(self.sync)[0], "Sin conexión")
        self.t += 15
        self.remoto.comprobar_disponibilidad.return_value = ("disponible", 0)
        self.sync.sincronizar()
        self.sync._revisar_indicador()
        self.assertEqual(indicador(self.sync)[0], "Supabase responde")
        self.assertEqual(self.sync.resumen_conexion()[1], 1000)
        self.remoto.ejecutar_rpc.assert_called_once()

    def test_cuenta_modificada_sin_red(self):
        self.sync.sincronizar()
        self.t += 30
        self.sync.repo.catalogo.return_value = {"usuario": [{"id_usuario": 3}]}
        self.remoto.ejecutar_rpc.side_effect = ErrorHTTP("Red", temporal=True)
        self.assertFalse(self.sync.sincronizar())
        self.assertEqual(indicador(self.sync)[0], "Sin conexión")
        self.t += 15
        self.sync._revisar_indicador()
        self.assertEqual(indicador(self.sync)[0], "Sincronización pendiente")
        self.assertEqual(self.sync.resumen_conexion()[1], 1000)
        self.t += 15
        def aceptar(*args):
            self.assertEqual(indicador(self.sync)[0], "Sincronizando…")
            return {"actualizado": True}
        self.remoto.ejecutar_rpc.side_effect = aceptar
        self.assertTrue(self.sync.sincronizar())
        self.assertEqual(self.sync.resumen_conexion(), ("disponible", 1060, 0, False))

    def test_autorizacion(self):
        self.remoto.ejecutar_rpc.side_effect = ErrorHTTP("Denegado", codigo=403)
        self.sync.sincronizar()
        self.sync._revisar_indicador()
        self.assertEqual(indicador(self.sync)[0], "Revisar vinculación")

    def test_caducidad(self):
        self.sync.sincronizar()
        self.t += 46
        self.assertEqual(indicador(self.sync)[0], "Sin verificar")

    def test_cola_completa(self):
        self.con.executemany(
            "INSERT INTO solicitud_remota (codigo,id_vendedor,id_cliente,id_salida,"
            "solicitud_cif,proximo_intento) VALUES (?,1,1,1,'prueba',9999)",
            [(str(i),) for i in range(22)])
        self.sync.sincronizar()
        self.assertIn("Reservas pendientes: 22", indicador(self.sync)[2])
        self.assertEqual(indicador(self.sync)[0], "Sincronización pendiente")

    def test_http(self):
        for codigo, esperado in [(200, "disponible"), (403, "configuracion"),
                                 (503, "no_verificado"), (None, "sin_conexion")]:
            def responder(req):
                self.assertEqual(req.method, "GET")
                self.assertEqual(req.url.path, "/auth/v1/health")
                self.assertNotIn("authorization", req.headers)
                if codigo is None:
                    raise httpx.ConnectTimeout("prueba")
                return httpx.Response(codigo, json={"name": "Auth", "version": "1"})
            cliente = ConexionSupabase(self.remoto.url, "sb_publishable_prueba",
                                       transporte=httpx.MockTransport(responder))
            self.assertEqual(cliente.comprobar_disponibilidad(), (esperado, 0))

    def test_sondeo_tardio_no_pisa_envio_nuevo(self):
        self.sync.sincronizar()
        self.t += 16
        def responder():
            self.sync.sincronizar(forzar=True)
            return "sin_conexion", 0
        self.remoto.comprobar_disponibilidad.side_effect = responder
        self.sync._revisar_indicador()
        self.assertEqual(self.sync.resumen_conexion()[:2], ("disponible", 1016))

    def test_respeta_espera_servidor(self):
        self.sync.sincronizar()
        self.remoto.comprobar_disponibilidad.return_value = ("no_verificado", 90)
        self.t += 15
        self.sync._revisar_indicador()
        self.t += 45
        self.sync._revisar_indicador()
        self.remoto.comprobar_disponibilidad.assert_called_once()

    def test_respuesta_ajena_no_da_verde(self):
        for contenido in [b"<html>login</html>", b"{}"]:
            cliente = ConexionSupabase(self.remoto.url, "sb_publishable_prueba",
                transporte=httpx.MockTransport(lambda req: httpx.Response(200, content=contenido)))
            self.assertEqual(cliente.comprobar_disponibilidad(), ("no_verificado", 0))

    def test_estado_local_desconocido_no_da_verde(self):
        from dominio.errores import Almacenamiento
        self.sync.sincronizar()
        self.sync.base.transaccion.side_effect = Almacenamiento("ocupado")
        self.sync._revisar_indicador()
        self.assertEqual(indicador(self.sync)[0], "Sin verificar")