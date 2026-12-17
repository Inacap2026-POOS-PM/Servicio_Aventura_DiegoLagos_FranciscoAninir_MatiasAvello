"""Mejoras de atención al cliente (#35): perfil, contacto del cliente y comprobante TXT."""
from aplicacion.servicio_cancelaciones import ServicioCancelaciones
from aplicacion.servicio_reservas import ServicioReservas
from dominio.cliente import Cliente
from dominio.errores import AccesoDenegado, DatosInvalidos
from dominio.pago import Pago
from dominio.reserva import SolicitudReserva
from dominio.usuario import Rol
from scripts.datos_ejemplo import generar_datos
from tests.base_agencia import BaseAgencia, cuenta


class TestPerfil(BaseAgencia):
    def test_ver_datos_propios(self):
        self.cambiar_rol()
        datos, rol = self.usuarios.mi_perfil()
        self.assertEqual((datos.nombre_usuario, datos.correo, rol),
                         ("vendedor", "vendedor@example.invalid", Rol.VENDEDOR))

    def test_cambiar_clave_valida_actual_nueva_y_confirmacion(self):
        self.cambiar_rol()
        nueva = "b2" + self.clave
        for actual, clave, confirmacion in (("incorrecta1", nueva, nueva),
                                            (self.clave, nueva, "otra" + nueva),
                                            (self.clave, "corta", "corta")):
            with self.subTest(actual=actual, clave=clave), self.assertRaises(DatosInvalidos):
                self.usuarios.cambiar_clave(actual, clave, confirmacion)
        self.usuarios.cambiar_clave(self.clave, nueva, nueva)
        # La sesión se cierra y solo la clave nueva permite volver a entrar, con el mismo rol.
        with self.assertRaises(AccesoDenegado):
            self.acceso.actual()
        with self.assertRaises(AccesoDenegado):
            self.entrar("vendedor")
        self.assertIs(self.acceso.iniciar_sesion("vendedor", nueva).rol, Rol.VENDEDOR)

    def test_sin_sesion_no_hay_perfil(self):
        self.acceso.cerrar_sesion()
        with self.assertRaises(AccesoDenegado):
            self.usuarios.mi_perfil()


class TestClientesYComprobante(BaseAgencia):
    def setUp(self):
        super().setUp()
        _, salidas = generar_datos(self.base, self.seguridad, self.acceso)
        self.usuarios.crear_usuario(cuenta("adminprueba"), Rol.ADMINISTRADOR, self.clave)
        self.cambiar_rol()
        id_cliente = self.clientes.registrar(Cliente(
            "Ana", "Prueba", "12345678-5", "+56900000000", "ana@example.invalid"))
        fila = next(f for f in salidas if f["cupo_maximo"] == 10)
        self.reservas = ServicioReservas(self.acceso, self.seguridad)
        self.codigo = self.reservas.confirmar(SolicitudReserva(
            fila["id_salida"], id_cliente, 3, 20000, Pago(60000, "debito"))).codigo

    def test_actualizar_contacto_sin_cambiar_rut_ni_nombre(self):
        ficha = self.clientes.actualizar_contacto("12.345.678-5", "+56911112222", "ana@otro.cl")
        self.assertEqual((ficha.nombre, ficha.rut, ficha.telefono, ficha.correo),
                         ("Ana", "123456785", "+56911112222", "ana@otro.cl"))
        with self.assertRaises(DatosInvalidos):
            self.clientes.actualizar_contacto("12345678-5", "123", "ana@otro.cl")
        self.assertEqual(self.clientes.buscar_por_rut("12345678-5").telefono, "+56911112222")
        with self.assertRaises(DatosInvalidos):
            self.clientes.actualizar_contacto("11111111-1", "+56911112222", "x@y.cl")

    def test_solo_el_vendedor_actualiza_clientes(self):
        self.entrar("adminprueba")
        with self.assertRaises(AccesoDenegado):
            self.clientes.actualizar_contacto("12345678-5", "+56911112222", "ana@otro.cl")

    def test_comprobante_sin_datos_sensibles(self):
        ServicioCancelaciones(self.acceso, self.seguridad).cancelar(self.codigo, 1, "Cambio de planes")
        texto = self.reservas.comprobante(self.codigo.lower())
        for esperado in (self.codigo, "Cliente: Ana Prueba", "3 comprados · 2 activos",
                         "$20.000 CLP", "$60.000 CLP · Débito", "devolución $20.000 CLP"):
            self.assertIn(esperado, texto)
        for oculto in ("12345678", "12.345.678", "+56900000000", "ana@example.invalid", "margen"):
            self.assertNotIn(oculto, texto)

    def test_comprobante_codigo_y_permisos(self):
        with self.assertRaises(DatosInvalidos):
            self.reservas.comprobante("VA-" + "0" * 32)
        self.entrar("adminprueba")
        with self.assertRaises(AccesoDenegado):
            self.reservas.comprobante(self.codigo)
