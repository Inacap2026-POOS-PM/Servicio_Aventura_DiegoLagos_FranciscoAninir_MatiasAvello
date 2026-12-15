from dominio.errores import AccesoDenegado, DatosInvalidos
from dominio.usuario import Rol
from tests.base_agencia import BaseAgencia, cuenta


class TestAcceso(BaseAgencia):
    def test_tercer_fallo_bloquea_cinco_minutos(self):
        for i in range(1, 4):
            with self.assertRaises(AccesoDenegado):
                self.acceso.iniciar_sesion("inicial", "incorrecta")
            with self.base.transaccion(False) as con:
                fila = con.execute("SELECT fallos, bloqueo_hasta FROM usuario").fetchone()
                self.assertEqual(tuple(fila), (i, None if i < 3 else self.ahora + 300))
        self.ahora += 299
        with self.assertRaises(AccesoDenegado):
            self.entrar("inicial")
        self.ahora += 1
        self.assertEqual(self.entrar("inicial").rol, Rol.SUPERADMINISTRADOR)

    def test_aviso_generico_y_nombre_literal(self):
        avisos = []
        for nombre in ("inicial", "inexistente", "' OR '1'='1"):
            with self.assertRaises(AccesoDenegado) as resultado:
                self.acceso.iniciar_sesion(nombre, "incorrecta")
            avisos.append(str(resultado.exception))
        self.assertEqual(len(set(avisos)), 1)
        self.assertEqual(self.entrar("inicial").nombre_usuario, "inicial")

    def test_vendedor_no_crea_administrador(self):
        self.cambiar_rol()
        with self.assertRaises(AccesoDenegado):
            self.usuarios.crear_usuario(cuenta("otra"), Rol.ADMINISTRADOR, self.clave)

    def test_sesion_cerrada_o_vencida(self):
        self.acceso.cerrar_sesion()
        with self.assertRaises(AccesoDenegado):
            self.usuarios.listar()
        self.entrar("inicial")
        self.ahora += 900
        with self.assertRaises(AccesoDenegado):
            self.usuarios.listar()

    def test_contrasenas_debiles(self):
        for valor in ("abc123", "sololetras"):
            with self.subTest(valor=valor), self.assertRaises(DatosInvalidos):
                self.usuarios.crear_usuario(cuenta("otra"), Rol.VENDEDOR, valor)