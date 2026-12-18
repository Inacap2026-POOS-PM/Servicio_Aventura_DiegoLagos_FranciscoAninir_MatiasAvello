"""Pruebas con SQLite temporal, los servicios del proyecto y un servidor simulado."""
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from dominio.errores import Conflicto
from dominio.usuario import Rol
from infraestructura.sincronizador_supabase import SincronizadorSupabase
from tests.base_agencia import BaseAgencia, cuenta


class IndicadorIntegrado(BaseAgencia):
    def setUp(self):
        super().setUp()
        self.remoto = Mock(url="https://ejemplo.supabase.co")
        self.remoto.ejecutar_rpc.return_value = {"actualizado": True}
        self.sync = SincronizadorSupabase(self.base, self.seguridad, self.remoto)
        self.usuarios.al_cambiar_cuenta = self.sync.avisar_cambio_cuenta
        with self.base.transaccion() as con:
            con.execute("UPDATE configuracion_sincronizacion SET vinculada=1, proyecto=?",
                        (self.remoto.url,))
        self.sync._token = "doble"
        self.sync._vence = self.sync.reloj() + 600
        self.assertTrue(self.sync.sincronizar())

    def test_cambio_durante_envio_y_rollback(self):
        def aceptar(*args):
            self.usuarios.crear_usuario(cuenta("segunda"), Rol.VENDEDOR, self.clave)
            return {"actualizado": True}

        self.usuarios.crear_usuario(cuenta("primera"), Rol.ADMINISTRADOR, self.clave)
        self.assertEqual(self.sync.resumen_conexion()[0], "pendiente")
        self.remoto.ejecutar_rpc.side_effect = aceptar
        self.assertTrue(self.sync.sincronizar(forzar=True))
        self.assertEqual(self.sync.resumen_conexion()[0], "pendiente")
        self.remoto.ejecutar_rpc.side_effect = None
        self.assertTrue(self.sync.sincronizar(forzar=True))
        filas = self.remoto.ejecutar_rpc.call_args.args[2]["p_datos"]["usuario"]
        self.assertEqual(len(filas), 3)
        self.assertTrue(all("hash_clave" not in fila for fila in filas))
        with self.assertRaises(Conflicto):
            self.usuarios.crear_usuario(cuenta("primera"), Rol.ADMINISTRADOR, self.clave)
        self.assertEqual(self.sync.resumen_conexion()[0], "disponible")

    def test_ventana_actualiza_y_cancela_temporizador(self):
        try:
            from tkinter import TclError, Tk
            from presentacion.ventana_principal import VentanaPrincipal
        except ImportError:
            self.skipTest("Requiere CustomTkinter.")
        try:
            Tk().destroy()
        except TclError:
            self.skipTest("Requiere pantalla.")
        reservas = SimpleNamespace(sincronizador=self.sync)
        ventana = VentanaPrincipal(self.acceso, self.usuarios, self.clientes, reservas, self.catalogo)
        self.addCleanup(ventana.destroy)
        ventana.report_callback_exception = Mock()
        ventana.mostrar_menu(self.entrar("inicial"))
        ventana.abrir("Cuentas")
        ventana.update()
        etiqueta = ventana.etiqueta_conexion
        self.assertIn("Supabase", etiqueta.cget("text"))
        self.sync.avisar_cambio_cuenta()
        ventana.after(1150, ventana.quit)
        ventana.mainloop()
        self.assertIn("pendiente", etiqueta.cget("text"))
        ventana.volver_inicio()
        ventana.cerrar.invoke()
        ventana.after(1150, ventana.quit)
        ventana.mainloop()
        ventana.report_callback_exception.assert_not_called()
        self.assertFalse(etiqueta.winfo_exists())