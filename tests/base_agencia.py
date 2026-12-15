"""Instalación temporal y aislada. Nunca se abre la base del equipo."""
import base64
import secrets
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from aplicacion.servicio_acceso import ServicioAcceso
from aplicacion.servicio_catalogo import ServicioCatalogo
from aplicacion.servicio_clientes import ServicioClientes
from aplicacion.servicio_usuarios import ServicioUsuarios
from dominio.usuario import DatosCuenta, Rol
from infraestructura.seguridad import Seguridad
from sqlite.conexion_sql import ConexionSQL


def cuenta(nombre):
    return DatosCuenta(nombre, "Persona Prueba", "+56900000000", nombre+"@example.invalid")


class BaseAgencia(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = ConexionSQL(Path(tmp.name) / "test.sqlite3")
        self.base.inicializar()
        self.seguridad = Seguridad(*(base64.urlsafe_b64encode(secrets.token_bytes(32)) for _ in range(2)))
        self.ahora = 10000
        self.acceso = ServicioAcceso(self.base, reloj=lambda: self.ahora,
                                    actividad=lambda: self.ahora)
        self.usuarios = ServicioUsuarios(self.acceso, self.seguridad)
        self.clave = "a1" + secrets.token_urlsafe(20)
        self.usuarios.crear_superadministrador(cuenta("inicial"), self.clave)
        self.entrar("inicial")
        self.catalogo = ServicioCatalogo(self.acceso, seguridad=self.seguridad)
        self.clientes = ServicioClientes(self.acceso, self.seguridad)

    def entrar(self, nombre):
        return self.acceso.iniciar_sesion(nombre, self.clave)

    def cambiar_rol(self, rol=Rol.VENDEDOR):
        self.usuarios.crear_usuario(cuenta(rol.value), rol, self.clave)
        return self.entrar(rol.value)