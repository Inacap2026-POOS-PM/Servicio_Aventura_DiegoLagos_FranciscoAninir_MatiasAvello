from dataclasses import replace
from dominio.cliente import Cliente
from dominio.destino import Destino
from dominio.errores import DatosInvalidos
from tests.base_agencia import BaseAgencia

FICHA = Cliente("Ana", "O'Higgins", "12.345.678-5", "+56900000002", "ana@example.invalid")


class TestCifrado(BaseAgencia):
    def test_sal_individual(self):
        self.cambiar_rol()
        with self.base.transaccion(False) as con:
            hashes = [r[0] for r in con.execute("SELECT hash_clave FROM usuario")]
        self.assertEqual(len(set(hashes)), 2)
        self.assertEqual([h[:4] for h in hashes], ["$2b$", "$2b$"])

    def test_rut_protegido_y_busqueda(self):
        self.cambiar_rol()
        identificador = self.clientes.registrar(FICHA)
        with self.base.transaccion(False) as con:
            dato = con.execute("SELECT rut_cif FROM cliente").fetchone()[0]
        self.assertNotIn(FICHA.normalizado().rut, dato)
        for rut in ("12.345.678-5", "12345678-5"):
            self.assertEqual(self.clientes.buscar_por_rut(rut),
                             replace(FICHA.normalizado(), id_cliente=identificador))

    def test_rechaza_rut_o_correo_invalido(self):
        self.cambiar_rol()
        for campos in ({"rut":"12345678-0"}, {"rut":"123456785"}, {"correo":"ana@invalido"}):
            with self.subTest(campos=campos), self.assertRaises(DatosInvalidos):
                self.clientes.registrar(replace(FICHA, **campos))

    def test_nombre_destino_se_guarda_como_dato(self):
        nombre = "x'); DROP TABLE destino;--"
        identificador = self.catalogo.registrar_destino(Destino(nombre, "Parque", "Lota", 0))
        self.assertEqual(self.catalogo.obtener_destino(identificador).nombre, nombre)
        self.assertEqual(len(self.catalogo.listar_destinos()), 1)