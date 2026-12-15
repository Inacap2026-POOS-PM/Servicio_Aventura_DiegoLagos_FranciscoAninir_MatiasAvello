from contextlib import redirect_stdout
from dataclasses import replace
from io import StringIO
from unittest.mock import patch

from dominio.cliente import Cliente
from dominio.errores import DatosInvalidos, AccesoDenegado
from dominio.guia import Guia
from dominio.usuario import Rol
from presentacion.consola_acceso import _ejecutar_opcion
from presentacion.mensajes import etiqueta_persona
from scripts.datos_ejemplo import generar_datos
from tests.base_agencia import BaseAgencia

GUIA = Guia("Ana Prueba", "+56900000001", "ana@example.invalid", ("lunes", "martes"))


class TestGuias(BaseAgencia):
    def test_contacto_protegido_y_recuperado(self):
        self.cambiar_rol(Rol.ADMINISTRADOR)
        identificador = self.catalogo.registrar_guia(GUIA)
        with self.base.transaccion(False) as con:
            fila = con.execute("SELECT * FROM guia").fetchone()
            for campo in ("nombre", "telefono", "correo"):
                self.assertNotIn(getattr(GUIA, campo), fila[campo+"_cif"])
        self.entrar("inicial")
        self.assertEqual(self.catalogo.listar_guias(), [replace(GUIA, id_guia=identificador)])

    def test_vendedor_sin_acceso(self):
        self.catalogo.registrar_guia(GUIA)
        self.cambiar_rol()
        with self.assertRaises(AccesoDenegado):
            self.catalogo.registrar_guia(GUIA)
        with self.assertRaises(AccesoDenegado):
            self.catalogo.listar_guias()

    def test_datos_invalidos_no_persisten(self):
        for campos in ({"telefono":"123"}, {"correo":"sin-dominio"},
                       {"dias_habilitados":("lunes"," LUNES ")}, {"id_guia":1}):
            with self.subTest(campos=campos), self.assertRaises(DatosInvalidos):
                self.catalogo.registrar_guia(replace(GUIA, **campos))
        self.assertEqual(self.catalogo.listar_guias(), [])

    def test_ejemplos_sin_duplicados(self):
        for nuevo in (True, False):
            creado, salidas = generar_datos(self.base, self.seguridad, self.acceso)
            self.assertEqual(creado, nuevo)
            self.assertEqual(sorted(s["cupo_maximo"] for s in salidas), [1, 10])
        self.assertEqual(len(self.catalogo.listar_guias()), 1)

    def test_menu_reintenta_dias_y_lista(self):
        admin = self.cambiar_rol(Rol.ADMINISTRADOR)
        entradas = ["1", GUIA.nombre, GUIA.telefono, GUIA.correo, "1,1", "1,2", "2", "0"]
        salida = StringIO()
        with patch("builtins.input", side_effect=entradas), redirect_stdout(salida):
            _ejecutar_opcion(admin, "2", self.usuarios, self.clientes, None, self.catalogo)
        self.assertIn(GUIA.correo, salida.getvalue())
        self.assertEqual(self.catalogo.listar_guias()[0].dias_habilitados, GUIA.dias_habilitados)

    def test_etiquetas_polimorficas(self):
        cliente = Cliente("Ana", "Prueba", "12.345.678-5", GUIA.telefono, GUIA.correo)
        personas = [self.acceso.actual(), cliente, GUIA]
        self.assertEqual(list(map(etiqueta_persona, personas)), ["Usuario", "Cliente", "Guía"])