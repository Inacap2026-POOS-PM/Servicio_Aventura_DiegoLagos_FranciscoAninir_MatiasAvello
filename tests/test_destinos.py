
"""Pruebas de dominio, autorización y persistencia de destinos."""

import base64
import secrets
import unittest

from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from cryptography.fernet import Fernet

from aplicacion.servicio_acceso import ServicioAcceso
from aplicacion.servicio_catalogo import ServicioCatalogo
from aplicacion.servicio_usuarios import ServicioUsuarios

from dominio.destino import Destino

from dominio.errores import (
    AccesoDenegado,
    Conflicto,
    DatosInvalidos,
)

from dominio.usuario import DatosCuenta, Rol

from infraestructura.repositorio_catalogo import (
    RepositorioCatalogo,
)

from infraestructura.repositorio_sincronizacion import (
    RepositorioSincronizacion,
)

from infraestructura.seguridad import Seguridad

from sqlite.conexion_sql import ConexionSQL


def crear_destino():
    """Genera una entidad ficticia para las pruebas."""

    return Destino(
        nombre="Parque O'Higgins",
        descripcion="Destino ficticio de prueba.",
        ubicacion="Santiago",
        entrada_clp=5000,
    )


def generar_clave():
    """Genera una contraseña temporal de prueba."""

    return "A1" + secrets.token_urlsafe(24)


class TestDestino(unittest.TestCase):

    def test_normalizacion(self):
        destino = replace(
            crear_destino(),
            nombre="  Parque O'Higgins  ",
            entrada_clp=0,
        ).normalizado()

        self.assertEqual(
            destino.nombre,
            "Parque O'Higgins",
        )

        self.assertEqual(
            destino.entrada_clp,
            0,
        )

        self.assertTrue(
            destino.disponible
        )

        self.assertIsNone(
            destino.id_destino
        )

    def test_datos_invalidos(self):

        casos = (
            {"nombre": ""},
            {"nombre": " "},
            {"nombre": "a" * 121},
            {"descripcion": ""},
            {"descripcion": "a" * 1001},
            {"ubicacion": ""},
            {"ubicacion": "a" * 201},
            {"ubicacion": "Lugar\ninválido"},
            {"entrada_clp": -1},
            {"entrada_clp": 100.5},
            {"entrada_clp": "5000"},
            {"entrada_clp": True},
            {"entrada_clp": 2**63},
            {"disponible": 1},
            {"disponible": "sí"},
            {"id_destino": 0},
            {"id_destino": -1},
        )

        for cambios in casos:

            with self.subTest(cambios=cambios):

                destino = replace(
                    crear_destino(),
                    **cambios,
                )

                with self.assertRaises(DatosInvalidos):
                    destino.normalizado()


class TestServicioCatalogo(unittest.TestCase):

    def setUp(self):

        temporal = TemporaryDirectory()

        self.addCleanup(temporal.cleanup)

        self.base = ConexionSQL(
            Path(temporal.name) / "catalogo.sqlite3"
        )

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

        self.usuarios = ServicioUsuarios(
            self.acceso,
            self.seguridad,
        )

        self.clave_admin = generar_clave()

        self.usuarios.crear_superadministrador(
            DatosCuenta(
                nombre_usuario="admin_prueba",
                nombre="Administrador Prueba",
                telefono="+56900000001",
                correo="admin@example.invalid",
            ),
            self.clave_admin,
        )

        self.acceso.iniciar_sesion(
            "admin_prueba",
            self.clave_admin,
        )

        self.catalogo = ServicioCatalogo(
            self.acceso
        )

    def test_registrar_modificar_listar(self):

        identificador = self.catalogo.registrar_destino(
            crear_destino()
        )

        registrado = self.catalogo.obtener_destino(
            identificador
        )

        self.assertEqual(
            registrado.nombre,
            "Parque O'Higgins",
        )

        self.assertEqual(
            registrado.descripcion,
            "Destino ficticio de prueba.",
        )

        self.assertEqual(
            registrado.ubicacion,
            "Santiago",
        )

        self.assertEqual(
            registrado.entrada_clp,
            5000,
        )

        modificado = replace(
            registrado,
            descripcion="Descripción actualizada",
            ubicacion="Región Metropolitana",
            entrada_clp=0,
        )

        self.catalogo.modificar_destino(
            identificador,
            modificado,
        )

        self.assertEqual(
            self.catalogo.obtener_destino(identificador),
            modificado,
        )

        self.catalogo.registrar_destino(
            replace(
                crear_destino(),
                nombre="Destino no disponible",
                disponible=False,
            )
        )

        disponibles = self.catalogo.listar_destinos()
        todos = self.catalogo.listar_destinos(False)

        self.assertEqual(len(disponibles), 1)
        self.assertEqual(len(todos), 2)

        self.assertEqual(
            disponibles[0].id_destino,
            identificador,
        )

        self.assertEqual(
            disponibles[0].entrada_clp,
            0,
        )

    def test_retirar_y_proteger_referencias(self):

        identificador = self.catalogo.registrar_destino(
            crear_destino()
        )

        repo = RepositorioCatalogo()

        with self.base.transaccion() as con:

            id_paquete = repo.paquetes.insertar(
                con,
                {
                    "nombre": "Paquete de prueba",
                    "descripcion": "Recorrido ficticio",
                    "activo": 1,
                },
            )

            repo.recorrido.insertar(
                con,
                {
                    "id_paquete": id_paquete,
                    "id_destino": identificador,
                    "orden_visita": 1,
                },
            )

        with self.assertRaises(Conflicto):
            self.catalogo.eliminar_destino(
                identificador
            )

        self.catalogo.retirar_destino(
            identificador
        )

        self.assertEqual(
            self.catalogo.listar_destinos(),
            [],
        )

        self.assertFalse(
            self.catalogo.obtener_destino(
                identificador
            ).disponible
        )

        with self.base.transaccion(
            escritura=False
        ) as con:

            relacion = repo.recorrido.obtener(
                con,
                id_paquete,
                identificador,
            )

            self.assertIsNotNone(relacion)

            self.assertEqual(
                con.execute(
                    "PRAGMA foreign_key_check"
                ).fetchall(),
                [],
            )

    def test_eliminar_sin_referencias(self):

        identificador = self.catalogo.registrar_destino(
            crear_destino()
        )

        self.catalogo.eliminar_destino(
            identificador
        )

        with self.assertRaises(DatosInvalidos):

            self.catalogo.obtener_destino(
                identificador
            )

        self.assertEqual(
            self.catalogo.listar_destinos(False),
            [],
        )

    def test_permisos(self):

        clave_administrador = generar_clave()
        clave_vendedor = generar_clave()

        self.usuarios.crear_usuario(
            DatosCuenta(
                nombre_usuario="administrador_prueba",
                nombre="Administrador Catalogo",
                telefono="+56900000002",
                correo="catalogo@example.invalid",
            ),
            Rol.ADMINISTRADOR,
            clave_administrador,
        )

        self.usuarios.crear_usuario(
            DatosCuenta(
                nombre_usuario="vendedor_prueba",
                nombre="Vendedor Prueba",
                telefono="+56900000003",
                correo="vendedor@example.invalid",
            ),
            Rol.VENDEDOR,
            clave_vendedor,
        )

        self.acceso.cerrar_sesion()

        self.acceso.iniciar_sesion(
            "administrador_prueba",
            clave_administrador,
        )

        identificador = self.catalogo.registrar_destino(
            crear_destino()
        )

        destino = self.catalogo.obtener_destino(
            identificador
        )

        self.assertEqual(
            destino.id_destino,
            identificador,
        )

        self.acceso.cerrar_sesion()

        self.acceso.iniciar_sesion(
            "vendedor_prueba",
            clave_vendedor,
        )

        operaciones = (
            (
                self.catalogo.registrar_destino,
                (crear_destino(),),
            ),
            (
                self.catalogo.modificar_destino,
                (identificador, destino),
            ),
            (
                self.catalogo.obtener_destino,
                (identificador,),
            ),
            (
                self.catalogo.listar_destinos,
                (),
            ),
            (
                self.catalogo.retirar_destino,
                (identificador,),
            ),
            (
                self.catalogo.eliminar_destino,
                (identificador,),
            ),
        )

        for operacion, argumentos in operaciones:

            with self.subTest(
                operacion=operacion.__name__
            ):

                with self.assertRaises(AccesoDenegado):
                    operacion(*argumentos)

        self.acceso.cerrar_sesion()

        with self.assertRaises(AccesoDenegado):
            self.catalogo.listar_destinos()

        self.acceso.iniciar_sesion(
            "admin_prueba",
            self.clave_admin,
        )

        self.assertEqual(
            self.catalogo.obtener_destino(identificador),
            destino,
        )

        self.assertEqual(
            len(self.catalogo.listar_destinos(False)),
            1,
        )

    def test_eliminacion_vinculada_y_catalogo(self):

        identificador = self.catalogo.registrar_destino(
            crear_destino()
        )

        repo = RepositorioSincronizacion(
            self.base
        )

        repo.inicializar()

        # Configuración local ficticia.
        # No realiza conexiones HTTP ni usa cuentas reales.

        with self.base.transaccion() as con:

            repo.guardar_credencial(
                con,
                "https://prueba.supabase.co",
                self.seguridad.cifrar(
                    secrets.token_urlsafe(32)
                ),
            )

        with self.assertRaises(Conflicto):

            self.catalogo.eliminar_destino(
                identificador
            )

        self.catalogo.retirar_destino(
            identificador
        )

        with self.base.transaccion(
            escritura=False
        ) as con:

            catalogo = repo.catalogo(con)

            destinos = catalogo["destino"]

            self.assertEqual(
                len(destinos),
                1,
            )

            self.assertEqual(
                destinos[0]["id_destino"],
                identificador,
            )

            self.assertEqual(
                destinos[0]["disponible"],
                0,
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
