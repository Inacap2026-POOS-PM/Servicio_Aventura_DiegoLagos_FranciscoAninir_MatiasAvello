from datetime import date, timedelta

from aplicacion.servicio_cancelaciones import ServicioCancelaciones
from aplicacion.servicio_reportes import ServicioReportes
from aplicacion.servicio_reservas import ServicioReservas
from dominio.cliente import Cliente
from dominio.errores import AccesoDenegado, Almacenamiento, Conflicto, DatosInvalidos
from dominio.pago import Pago
from dominio.reserva import SolicitudReserva
from dominio.usuario import Rol
from infraestructura.repositorio_sincronizacion import RepositorioSincronizacion
from scripts.datos_ejemplo import generar_datos
from tests.base_agencia import BaseAgencia, cuenta


class TestPostventa(BaseAgencia):
    def setUp(self):
        super().setUp()
        _, salidas = generar_datos(self.base, self.seguridad, self.acceso)
        self.usuarios.crear_usuario(cuenta("adminprueba"), Rol.ADMINISTRADOR, self.clave)
        self.cambiar_rol()
        cliente = self.clientes.registrar(Cliente(
            "Ana", "Prueba", "12345678-5", "+56900000000", "ana@example.invalid"))
        fila = next(f for f in salidas if f["cupo_maximo"] == 10)
        self.fecha = date.fromisoformat(fila["inicio"])
        self.salida = fila["id_salida"]
        self.ventas = ServicioReservas(self.acceso, self.seguridad)
        self.atencion = ServicioCancelaciones(self.acceso, self.seguridad)
        self.reportes = ServicioReportes(self.acceso)
        self.datos = SolicitudReserva(self.salida, cliente, 3, 20000, Pago(60000, "debito"))
        self.codigo = self.ventas.confirmar(self.datos).codigo

    def test_historial_cifrado_y_filtros(self):
        historial = self.ventas.buscar(self.codigo.lower())
        self.assertEqual(len(historial), 1)
        self.assertEqual(historial, self.ventas.buscar("12.345.678-5"))
        self.assertEqual(historial, self.ventas.buscar("12345678-5"))
        fila = historial[0]
        self.assertEqual(historial, self.ventas.buscar(self.codigo, fila["id_vendedor"], fila["id_paquete"]))
        self.assertEqual(self.ventas.buscar(self.codigo, fila["id_vendedor"] + 1), [])
        self.assertEqual(self.ventas.buscar(self.codigo, paquete=fila["id_paquete"] + 1), [])
        self.assertNotIn("rut_cif", fila)
        with self.assertRaises(DatosInvalidos):
            self.ventas.buscar("VA-123")

    def test_corregir_conserva_reintento_y_vendedor(self):
        antes = self.ventas.buscar(self.codigo)[0]
        self.entrar("inicial")
        self.usuarios.crear_usuario(cuenta("relevo"), Rol.VENDEDOR, self.clave)
        self.entrar("relevo")
        self.atencion.corregir_observaciones(self.codigo, "Nuevo punto de encuentro")
        despues = self.ventas.buscar(self.codigo)[0]
        self.assertEqual(despues["observaciones"], "Nuevo punto de encuentro")
        self.assertEqual(antes["id_vendedor"], despues["id_vendedor"])
        self.entrar(Rol.VENDEDOR.value)
        self.assertEqual(self.ventas.confirmar(self.datos).codigo, self.codigo)

    def test_parcial_total_reporte(self):
        reembolso = self.atencion.cancelar(self.codigo, 1, "Cambio de planes")
        self.assertEqual((reembolso.monto_clp, reembolso.medio, reembolso.cupos_activos),
                         (20000, "debito", 2))
        self.assertIsNone(self.atencion.cancelar(self.codigo, 2, "Viaje suspendido"))
        self.assertEqual(self.ventas.cotizar(self.salida, 1).cupos_disponibles, 8)
        with self.assertRaises(Conflicto):
            self.atencion.cancelar(self.codigo, 1, "Otra gestión")
        self.entrar("adminprueba")
        def reporte():
            return next(f for f in self.reportes.por_periodo(self.fecha, self.fecha)
                        if f["id_salida"] == self.salida)
        fila = reporte()
        self.assertEqual((fila["ocupacion"], fila["neto"]), (20, 40000))
        self.assertEqual(fila["resultado"], 40000-fila["gasto_fijo_clp"]-2*(
            fila["entradas_clp"]+fila["gasto_var_clp"]))
        solicitud = self.atencion.pendientes()[0]
        ident = solicitud["id_cancelacion"]
        self.assertEqual(self.atencion.resolver(self.codigo, ident, True).monto_clp, 40000)
        with self.assertRaises(Conflicto):
            self.atencion.resolver(self.codigo, ident, True)
        self.assertEqual(reporte()["pagos"], 60000)
        self.assertEqual(reporte()["neto"], 0)
        self.entrar(Rol.VENDEDOR.value)
        self.assertEqual(self.ventas.cotizar(self.salida, 1).cupos_disponibles, 10)
        self.assertEqual(self.ventas.buscar(self.codigo)[0]["estado"], "cancelada")

    def test_rechazo_y_permisos(self):
        with self.assertRaises(AccesoDenegado):
            self.reportes.por_periodo(self.fecha, self.fecha)
        with self.assertRaises(AccesoDenegado):
            self.atencion.pendientes()
        with self.assertRaises(DatosInvalidos):
            self.atencion.cancelar(self.codigo, 4, "Exceso")
        with self.assertRaises(DatosInvalidos):
            self.atencion.cancelar(self.codigo, 1, " ")
        self.atencion.cancelar(self.codigo, 3, "Motivo de prueba")
        self.entrar("inicial")
        identificador = self.atencion.pendientes()[0]["id_cancelacion"]
        self.atencion.resolver(self.codigo, identificador, False)
        self.assertEqual(self.atencion.pendientes(), [])
        self.assertEqual(sum(f["neto"] for f in self.reportes.por_periodo(self.fecha, self.fecha)), 60000)
        with self.assertRaises(DatosInvalidos):
            self.reportes.por_periodo(self.fecha, self.fecha - timedelta(days=1))
        with self.assertRaises(AccesoDenegado):
            self.atencion.cancelar(self.codigo, 1, "No autorizado")

    def test_fallo_devolucion_revierte_y_vinculo_protege(self):
        with self.base.transaccion() as con:
            con.execute("""CREATE TRIGGER falla BEFORE INSERT ON devolucion
                           BEGIN SELECT RAISE(ABORT, 'fallo de prueba'); END""")
        with self.assertRaises((Almacenamiento, Conflicto)):
            self.atencion.cancelar(self.codigo, 1, "Prueba")
        self.assertEqual(self.ventas.buscar(self.codigo)[0]["activos"], 3)
        RepositorioSincronizacion(self.base).inicializar()
        with self.base.transaccion() as con:
            self.assertEqual(con.execute("SELECT count(*) FROM cancelacion").fetchone()[0], 0)
            con.execute("UPDATE configuracion_sincronizacion SET vinculada=1")
        with self.assertRaises(Conflicto):
            self.atencion.cancelar(self.codigo, 3, "No procede")

    def test_parcial_con_menos_de_48_horas_requiere_aprobacion(self):
        vispera = ServicioCancelaciones(self.acceso, self.seguridad,
                                        hoy=lambda: self.fecha - timedelta(days=1))
        self.assertIsNone(vispera.cancelar(self.codigo, 1, "Enfermedad"))
        self.assertEqual(self.ventas.buscar(self.codigo)[0]["activos"], 3)
        with self.assertRaises(Conflicto):
            vispera.cancelar(self.codigo, 1, "Otra solicitud")
        self.entrar("adminprueba")
        pendiente = vispera.pendientes()[0]
        self.assertEqual(pendiente["cantidad"], 1)
        devolucion = vispera.resolver(self.codigo, pendiente["id_cancelacion"], True)
        self.assertEqual((devolucion.monto_clp, devolucion.cupos_activos), (20000, 2))

    def test_parcial_con_48_horas_se_aplica_de_inmediato(self):
        a_tiempo = ServicioCancelaciones(self.acceso, self.seguridad,
                                         hoy=lambda: self.fecha - timedelta(days=2))
        self.assertEqual(a_tiempo.cancelar(self.codigo, 1, "Cambio de planes").cupos_activos, 2)

    def test_mis_ventas_y_actividad_por_fecha_de_compra(self):
        hoy = date.today()
        self.atencion.cancelar(self.codigo, 1, "Cambio de planes")
        mias = self.reportes.mis_ventas(hoy, hoy)
        self.assertEqual([(f["codigo"], f["activos"], f["neto"]) for f in mias], [(self.codigo, 2, 40000)])
        self.assertFalse({"gasto_fijo_clp", "gasto_var_clp", "margen_pct"} & set(mias[0]))
        self.assertEqual(self.reportes.mis_ventas(hoy - timedelta(days=1), hoy - timedelta(days=1)), [])
        with self.assertRaises(AccesoDenegado):
            self.reportes.por_vendedor(hoy, hoy)
        self.entrar("adminprueba")
        self.assertEqual([(f["vendedor"], f["reservas"], f["activos"], f["neto"])
                          for f in self.reportes.por_vendedor(hoy, hoy)], [("vendedor", 1, 2, 40000)])
        with self.assertRaises(AccesoDenegado):
            self.reportes.mis_ventas(hoy, hoy)
        # Otro vendedor no ve ventas ajenas.
        self.entrar("inicial")
        self.usuarios.crear_usuario(cuenta("vendedor2"), Rol.VENDEDOR, self.clave)
        self.entrar("vendedor2")
        self.assertEqual(self.reportes.mis_ventas(hoy, hoy), [])

    def _verificar_aprobacion_fuera_de_plazo(self, cantidad, dias):
        hoy = self.fecha - timedelta(days=1)
        servicio = ServicioCancelaciones(self.acceso, self.seguridad, hoy=lambda: hoy)
        self.assertIsNone(servicio.cancelar(self.codigo, cantidad, "Cambio de planes"))
        self.entrar("adminprueba")
        pendiente = servicio.pendientes()[0]
        identificador = pendiente["id_cancelacion"]
        hoy = self.fecha + timedelta(days=dias)
        with self.assertRaises(Conflicto):
            servicio.resolver(self.codigo, identificador, True)
        self.assertEqual(servicio.pendientes(), [pendiente])
        self.assertIsNone(servicio.resolver(self.codigo, identificador, False))
        self.assertEqual(servicio.pendientes(), [])
        with self.base.transaccion(False) as con:
            detalle = servicio.repo.detalle(con, self.codigo)
            self.assertEqual((detalle["estado"], detalle["activos"]), ("confirmada", 3))
            self.assertEqual(con.execute("SELECT COUNT(*) FROM devolucion").fetchone()[0], 0)
            self.assertEqual(servicio.repo.cancelaciones.obtener(con, identificador)["estado"],
                             "rechazada")

    def test_parcial_no_se_aprueba_el_dia_de_inicio(self):
        self._verificar_aprobacion_fuera_de_plazo(1, 0)

    def test_total_no_se_aprueba_despues_del_inicio(self):
        self._verificar_aprobacion_fuera_de_plazo(3, 1)

    def test_consola_fuera_de_plazo_solo_rechaza(self):
        from unittest.mock import patch
        from presentacion.vista_cancelaciones import resolver_solicitudes
        self.atencion.cancelar(self.codigo, 3, "Cambio de planes")
        self.entrar("adminprueba")
        self.atencion.hoy = lambda: self.fecha
        ident = self.atencion.pendientes()[0]["id_cancelacion"]
        with patch("presentacion.vista_cancelaciones.leer_entero", return_value=ident), \
                patch("presentacion.vista_cancelaciones.leer_opcion", side_effect=["2", "s"]) as opciones, \
                patch("builtins.print"):
            resolver_solicitudes(self.atencion)
        self.assertEqual(opciones.call_args_list[0].args[1], {"0", "2"})
        self.assertFalse(self.atencion.pendientes())
