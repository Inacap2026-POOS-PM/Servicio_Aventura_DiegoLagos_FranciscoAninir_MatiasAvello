from aplicacion.servicio_acceso import ServicioAcceso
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

    def test_aviso_de_bloqueo_no_revela_cuentas(self):
        for _ in range(3):
            with self.assertRaises(AccesoDenegado):
                self.acceso.iniciar_sesion("inicial", "incorrecta")
        # Al volver a abrir la aplicación solo queda el bloqueo guardado en SQLite.
        self.acceso = ServicioAcceso(self.base, reloj=lambda: self.ahora,
                                     actividad=lambda: self.ahora)
        for intentos, esperado in ((1, 0), (2, 300)):
            for nombre in ("inicial", "inexistente"):
                for _ in range(intentos):
                    with self.assertRaises(AccesoDenegado):
                        self.acceso.iniciar_sesion(nombre, "incorrecta")
            self.assertEqual([self.acceso.segundos_bloqueo(n) for n in ("inicial", "inexistente")],
                             [esperado, esperado])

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