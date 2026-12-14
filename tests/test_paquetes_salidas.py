"""Pruebas de paquetes, salidas y agenda del guía (H05, H06 y H07)."""

import base64
import json
import secrets
import unittest
from dataclasses import replace
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from cryptography.fernet import Fernet

from aplicacion.servicio_acceso import ServicioAcceso
from aplicacion.servicio_catalogo import ServicioCatalogo
from aplicacion.servicio_usuarios import ServicioUsuarios
from dominio.destino import Destino
from dominio.errores import AccesoDenegado, Conflicto, DatosInvalidos
from dominio.guia import DIAS_SEMANA
from dominio.salida import Salida
from dominio.usuario import DatosCuenta, Rol
from infraestructura.repositorio_base import RepositorioBase
from infraestructura.seguridad import Seguridad
from sqlite.conexion_sql import ConexionSQL

HOY = date(2026, 12, 14)


def crear_salida(**cambios):
    """Salida ficticia de dos días con margen del 25 %."""
    salida = Salida(
        inicio=date(2027, 1, 15),
        termino=date(2027, 1, 16),
        lugar="Plaza de prueba",
        cupo_maximo=10,
        gasto_var_clp=2_000,
        gasto_fijo_clp=10_000,
        pax_previstos=10,
        margen_pct=25,
    )
    return replace(salida, **cambios)


class TestPaquetesSalidas(unittest.TestCase):

    def setUp(self):
        temporal = TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.base = ConexionSQL(Path(temporal.name) / "prueba.sqlite3")
        self.base.inicializar()
        seguridad = Seguridad(
            Fernet.generate_key(),
            base64.urlsafe_b64encode(secrets.token_bytes(32)),
        )
        self.acceso = ServicioAcceso(self.base)
        self.usuarios = ServicioUsuarios(self.acceso, seguridad)
        clave = "A1" + secrets.token_urlsafe(24)
        self.usuarios.crear_superadministrador(
            DatosCuenta(
                "admin_prueba", "Administrador Prueba",
                "+56900000001", "admin@example.invalid",
            ),
            clave,
        )
        self.acceso.iniciar_sesion("admin_prueba", clave)
        self.catalogo = ServicioCatalogo(self.acceso, hoy=lambda: HOY)
        self.mina = self.catalogo.registrar_destino(
            Destino("Mina de prueba", "Ficticio", "Lota", 5_000)
        )
        self.museo = self.catalogo.registrar_destino(
            Destino("Museo de prueba", "Ficticio", "Concepción", 7_000)
        )
        self.guia = self.crear_guia(DIAS_SEMANA)

    def crear_guia(self, dias):
        with self.base.transaccion() as con:
            return self.catalogo.repo.guias.insertar(con, {
                "nombre_cif": "x", "telefono_cif": "x", "correo_cif": "x",
                "dias_habilitados": json.dumps(dias),
            })

    def crear_paquete(self):
        return self.catalogo.crear_paquete(
            "Ruta de prueba", "Ficticio", [self.museo, self.mina]
        )

    def contar(self, consulta):
        with self.base.transaccion(escritura=False) as con:
            return con.execute(consulta).fetchone()[0]

    def test_paquete_conserva_orden_y_suma_entradas(self):
        paquete = self.catalogo.obtener_paquete(self.crear_paquete())
        self.assertEqual(
            [d.id_destino for d in paquete.destinos], [self.museo, self.mina]
        )
        self.assertEqual(paquete.calcular_entradas(), 12_000)

    def test_paquete_invalido_no_se_guarda(self):
        self.catalogo.retirar_destino(self.mina)
        for ids in ([], [self.museo, self.museo], [999], [self.mina]):
            with self.subTest(ids=ids):
                with self.assertRaises(DatosInvalidos):
                    self.catalogo.crear_paquete("Ruta", "Ficticio", ids)
        self.assertEqual(self.contar("SELECT COUNT(*) FROM paquete"), 0)

    def test_fallo_a_medias_no_deja_nada(self):
        original = RepositorioBase.insertar

        def fallar(repo, con, datos):
            if datos.get("orden_visita") == 2:
                raise RuntimeError("Fallo simulado")
            return original(repo, con, datos)

        with patch.object(RepositorioBase, "insertar", fallar):
            with self.assertRaises(RuntimeError):
                self.crear_paquete()
        self.assertEqual(self.contar("SELECT COUNT(*) FROM paquete"), 0)
        self.assertEqual(self.contar("SELECT COUNT(*) FROM paquete_destino"), 0)

    def test_programar_guarda_el_precio(self):
        self.catalogo.programar_salida(
            self.crear_paquete(), self.guia, crear_salida()
        )
        self.assertEqual(self.contar("SELECT entradas_clp FROM salida"), 12_000)
        self.assertEqual(self.contar("SELECT precio_clp FROM salida"), 20_000)

    def test_salida_invalida(self):
        paquete = self.crear_paquete()
        casos = (
            {"termino": date(2027, 1, 14)},
            {"inicio": HOY},
            {"cupo_maximo": 0},
            {"lugar": "  "},
            {"margen_pct": 100},
        )
        for cambios in casos:
            with self.subTest(cambios=cambios):
                with self.assertRaises(DatosInvalidos):
                    self.catalogo.programar_salida(
                        paquete, self.guia, crear_salida(**cambios)
                    )
        self.assertEqual(self.contar("SELECT COUNT(*) FROM salida"), 0)

    def test_guia_no_puede_tener_salidas_cruzadas(self):
        paquete = self.crear_paquete()
        self.catalogo.programar_salida(paquete, self.guia, crear_salida())
        cruzada = crear_salida(
            inicio=date(2027, 1, 16), termino=date(2027, 1, 17)
        )
        with self.assertRaises(Conflicto):
            self.catalogo.programar_salida(paquete, self.guia, cruzada)
        # Otro guía sí puede, y el mismo guía puede al día siguiente.
        otro = self.crear_guia(DIAS_SEMANA)
        self.catalogo.programar_salida(paquete, otro, cruzada)
        self.catalogo.programar_salida(paquete, self.guia, crear_salida(
            inicio=date(2027, 1, 17), termino=date(2027, 1, 17)
        ))
        self.assertEqual(self.contar("SELECT COUNT(*) FROM salida"), 3)

    def test_guia_no_trabaja_ese_dia(self):
        guia = self.crear_guia(["lunes"])  # 15/01/2027 es viernes.
        with self.assertRaises(Conflicto):
            self.catalogo.programar_salida(
                self.crear_paquete(), guia, crear_salida()
            )

    def test_vendedor_no_puede_gestionar(self):
        paquete = self.crear_paquete()
        clave = "A1" + secrets.token_urlsafe(24)
        self.usuarios.crear_usuario(
            DatosCuenta(
                "vendedor_prueba", "Vendedor Prueba",
                "+56900000002", "vendedor@example.invalid",
            ),
            Rol.VENDEDOR,
            clave,
        )
        self.acceso.iniciar_sesion("vendedor_prueba", clave)
        with self.assertRaises(AccesoDenegado):
            self.crear_paquete()
        with self.assertRaises(AccesoDenegado):
            self.catalogo.programar_salida(paquete, self.guia, crear_salida())


if __name__ == "__main__":
    unittest.main()
