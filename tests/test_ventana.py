"""Ventana por rol (H13). Se omite si el equipo no tiene Tkinter, customtkinter o pantalla."""
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from aplicacion.servicio_cancelaciones import ServicioCancelaciones
from aplicacion.servicio_reportes import ServicioReportes
from aplicacion.servicio_reservas import ServicioReservas
from dominio.cliente import Cliente
from dominio.errores import AccesoDenegado
from dominio.pago import Pago
from dominio.reserva import SolicitudReserva
from dominio.usuario import Rol
from scripts.datos_ejemplo import generar_datos
from tests.base_agencia import BaseAgencia, cuenta

try:
    import customtkinter  # noqa: F401
    from tkinter import TclError, Tk
except ImportError:
    HAY_VENTANA = False
else:
    try:
        Tk().destroy()
        HAY_VENTANA = True
    except TclError:
        HAY_VENTANA = False


class TestVistasSinSQL(unittest.TestCase):
    def test_presentacion_no_contiene_sql(self):
        for archivo in Path("presentacion").glob("*.py"):
            texto = archivo.read_text(encoding="utf-8").upper()
            for orden in ("SELECT ", "INSERT INTO", "UPDATE ", "DELETE FROM"):
                with self.subTest(archivo=archivo.name, orden=orden):
                    self.assertNotIn(orden, texto)


@unittest.skipUnless(HAY_VENTANA, "Requiere Tkinter, customtkinter y una pantalla.")
class TestVentana(BaseAgencia):
    def setUp(self):
        super().setUp()
        from presentacion.ventana_principal import VentanaPrincipal
        _, salidas = generar_datos(self.base, self.seguridad, self.acceso)
        self.usuarios.crear_usuario(cuenta("administrador"), Rol.ADMINISTRADOR, self.clave)
        self.cambiar_rol()
        cliente = self.clientes.registrar(Cliente(
            "Ana", "Prueba", "12345678-5", "+56900000000", "ana@example.invalid"))
        fila = next(f for f in salidas if f["cupo_maximo"] == 10)
        self.inicio_salida = date.fromisoformat(fila["inicio"])
        reservas = ServicioReservas(self.acceso, self.seguridad)
        self.codigo = reservas.confirmar(SolicitudReserva(
            fila["id_salida"], cliente, 3, 20000, Pago(60000, "debito"))).codigo
        # Cancelar los 3 cupos deja una solicitud total pendiente para el administrador.
        ServicioCancelaciones(self.acceso, self.seguridad).cancelar(self.codigo, 3, "Viaje suspendido")
        self.ventana = VentanaPrincipal(self.acceso, self.usuarios, self.clientes, reservas,
                                        self.catalogo)
        self.ventana.withdraw()
        self.addCleanup(self.ventana.destroy)

    def ingresar(self, nombre, clave):
        """Devuelve el aviso si se rechaza, o None si entra al menú."""
        inicio = self.ventana.contenido
        inicio.usuario.delete(0, "end")
        inicio.usuario.insert(0, nombre)
        inicio.clave.insert(0, clave)
        inicio.entrar()
        if self.ventana.contenido is not inicio:
            return None
        self.assertEqual(inicio.clave.get(), "")
        return inicio.aviso.cget("text")

    def test_bloqueo_visible_y_cambio_de_usuario(self):
        inicio = self.ventana.contenido
        for nombre in ("inicial", "inexistente"):
            for _ in range(2):
                self.assertIn("Usuario o contraseña", self.ingresar(nombre, "incorrecta1"))
            self.assertIn("05:00", self.ingresar(nombre, "incorrecta1"))
            self.assertEqual(inicio.boton.cget("state"), "disabled")
            inicio.entrar()
            self.assertIn("05:00", inicio.aviso.cget("text"))
        inicio.usuario.delete(0, "end")
        inicio.usuario.insert(0, "administrador")
        self.assertEqual(inicio.boton.cget("state"), "normal")
        self.ahora += 299
        self.assertIn("00:01", self.ingresar("INICIAL", self.clave))
        self.ahora += 1
        self.ventana.after(1150, self.ventana.quit)
        self.ventana.mainloop()
        self.assertEqual(inicio.boton.cget("state"), "normal")
        self.assertIsNone(self.ingresar("inicial", self.clave))

    def test_menu_segun_rol(self):
        from presentacion.ventana_principal import CATALOGO
        esperado = {"vendedor": ["Salidas disponibles", "Buscar reserva", "Clientes", "Mis ventas",
                                 "Mi perfil"],
                    "administrador": [*CATALOGO, "Actividad de vendedores", "Mi perfil"],
                    "inicial": ["Cuentas", *CATALOGO, "Actividad de vendedores", "Mi perfil"]}
        for nombre, secciones in esperado.items():
            with self.subTest(nombre=nombre):
                self.assertIsNone(self.ingresar(nombre, self.clave))
                self.assertEqual(list(self.ventana.botones), secciones)
                # Una tercera fila de mosaicos no cabe en el alto inicial de la ventana (680 px).
                filas = {m.grid_info()["row"] for m in self.ventana.botones.values()}
                self.assertLessEqual(len(filas), 2)
                self.ventana.cerrar.invoke()

    def test_cerrar_sesion_exige_volver_a_entrar(self):
        from presentacion.inicio_sesion import InicioSesion
        self.ingresar("administrador", self.clave)
        self.ventana.cerrar.invoke()
        self.assertIsInstance(self.ventana.contenido, InicioSesion)
        with self.assertRaises(AccesoDenegado):
            ServicioReportes(self.acceso).por_periodo(self.inicio_salida, self.inicio_salida)

    def test_servicio_rechaza_cuentas_aunque_se_abra_la_vista(self):
        from presentacion.vista_superadministrador import VistaCuentas
        self.ingresar("vendedor", self.clave)
        vista = VistaCuentas(self.ventana.area, self.ventana)
        self.assertEqual(vista.tabla.get_children(), ())
        self.assertEqual(vista.aviso.cget("text"),
                         "Tu cuenta no tiene permiso para administrar usuarios.")
        self.assertIn("Buscar reserva", self.ventana.botones)

    def test_vendedor_busca_por_rut_con_y_sin_puntos(self):
        self.ingresar("vendedor", self.clave)
        self.assertTrue(self.ventana.abrir("Salidas disponibles").tabla.get_children())
        vista = self.ventana.abrir("Buscar reserva")
        for valor in ("12.345.678-5", "12345678-5", self.codigo):
            with self.subTest(valor=valor):
                vista.valor.delete(0, "end")
                vista.valor.insert(0, valor)
                vista.buscar()
                filas = [vista.tabla.item(i, "values") for i in vista.tabla.get_children()]
                self.assertEqual([f[0] for f in filas], [self.codigo])

        vista._vendedor.insert(0, "0")
        vista.buscar()
        self.assertEqual(vista.tabla.get_children(), ())
        vista._vendedor.delete(0, "end")
        vista._paquete.insert(0, filas[0][-2])
        vista.buscar()
        self.assertEqual(len(vista.tabla.get_children()), 1)

    def test_fuera_de_plazo_solo_rechazo(self):
        self.ingresar("administrador", self.clave)
        vista = self.ventana.abrir("Cancelaciones")
        vista.servicio.hoy = lambda: self.inicio_salida
        vista.refrescar()
        item = vista.tabla.get_children()[0]
        vista.tabla.selection_set(item)
        vista.tabla.event_generate("<<TreeviewSelect>>")
        self.assertEqual(vista.tabla.set(item, "Plazo"), "Fuera de plazo")
        self.assertEqual(vista.aprobar.cget("state"), "disabled")
        self.assertEqual(vista.rechazar.cget("state"), "normal")
        with patch("presentacion.vista_administrador.messagebox.askyesno", return_value=True) as aviso:
            vista.resolver(True)
            aviso.assert_not_called()
            vista.rechazar.invoke()
        self.assertFalse(vista.servicio.pendientes())

    def test_vendedor_salida_iniciada_conserva_consulta(self):
        self.ingresar("vendedor", self.clave)
        vista = self.ventana.abrir("Buscar reserva")
        vista._servicio.hoy = lambda: self.inicio_salida
        vista.valor.insert(0, self.codigo)
        vista.buscar()
        vista.tabla.selection_set(vista.tabla.get_children()[0])
        vista.tabla.event_generate("<<TreeviewSelect>>")
        self.assertEqual(vista.cancelar.cget("state"), "disabled")
        self.assertIn("ya comenzó", vista.aviso.cget("text"))
        with patch("presentacion.vista_agente.ver_texto") as mostrar:
            vista._comprobante()
            mostrar.assert_called_once()

    def test_administrador_aprueba_cancelacion_y_ve_reporte(self):
        self.ingresar("administrador", self.clave)
        vista = self.ventana.abrir("Cancelaciones")
        vista.tabla.selection_set(vista.tabla.get_children()[0])
        with patch("presentacion.vista_administrador.messagebox.askyesno", return_value=True):
            vista.resolver(True)
        self.assertEqual(vista.aviso.cget("text"), "Devolución registrada por $60.000 CLP al "
                                                   "medio debito. Cupos activos: 0.")
        reporte = self.ventana.abrir("Reportes")
        for entrada in (reporte.desde, reporte.hasta):
            entrada.insert(0, self.inicio_salida.isoformat())
        reporte.consultar()
        self.assertTrue(reporte.tabla.get_children())
        self.assertIn("Total neto $0 CLP", reporte.aviso.cget("text"))

    def test_superadministrador_crea_y_desactiva_cuenta(self):
        self.ingresar("inicial", self.clave)
        vista = self.ventana.abrir("Cuentas")
        for nombre, valor in zip(vista.campos, ("nuevo", "Nueva Persona", "+56911111111",
                                                "nuevo@example.invalid")):
            vista.campos[nombre].insert(0, valor)
        vista.clave.insert(0, "corta")
        vista.crear()
        self.assertNotEqual(vista.aviso.cget("text"), "Cuenta creada.")
        vista.clave.delete(0, "end")
        vista.clave.insert(0, "a1" + self.clave)
        vista.crear()
        self.assertEqual(vista.aviso.cget("text"), "Las contraseñas no coinciden.")
        vista.confirmacion.insert(0, "a1" + self.clave)
        vista.crear()
        self.assertEqual(vista.aviso.cget("text"), "Cuenta creada.")
        fila = next(i for i in vista.tabla.get_children()
                    if vista.tabla.item(i, "values")[1] == "nuevo")
        vista.tabla.selection_set(fila)
        with patch("presentacion.vista_superadministrador.messagebox.askyesno", return_value=True):
            vista.desactivar()
        self.assertEqual(vista.aviso.cget("text"), "Cuenta desactivada.")
        estados = {vista.tabla.item(i, "values")[1]: vista.tabla.item(i, "values")[3]
                   for i in vista.tabla.get_children()}
        self.assertEqual(estados["nuevo"], "Desactivada")

    def test_venta_desde_el_formulario_con_pago_exacto(self):
        from presentacion.vista_agente import _reservar
        from dominio.pago import PagoIncompleto
        self.ingresar("vendedor", self.clave)
        vista = self.ventana.abrir("Salidas disponibles")
        salida = next(s for s in self.catalogo.listar_salidas_vigentes() if s.cupo_maximo == 10)
        with patch("presentacion.vista_agente.formulario") as dialogo:
            _reservar(vista, salida)
        enviar = dialogo.call_args.args[3]
        campos = {"rut": "12345678-5", "cantidad": "2", "monto": "1",
                  "medio": "Efectivo", "movilidad": "Sin indicar", "observaciones": ""}
        with self.assertRaises(PagoIncompleto):
            enviar(campos, vista)
        campos["monto"] = str(2 * salida.precio_clp)
        with patch("presentacion.vista_agente.messagebox.askyesno", return_value=True):
            respuesta = enviar(campos, vista)
        self.assertIn("Reserva confirmada", respuesta)
        self.assertEqual(len(self.ventana.reservas.buscar(campos["rut"])), 2)

    def test_destino_desde_ventana_administrativa(self):
        from presentacion import vista_administrador
        self.ingresar("administrador", self.clave)
        with patch.object(vista_administrador, "boton") as botones:
            vista = self.ventana.abrir("Destinos")
        nuevo = next(llamada.args[2] for llamada in botones.call_args_list if llamada.args[1] == "Nuevo")
        with patch.object(vista_administrador, "formulario") as dialogo:
            nuevo()
        enviar = dialogo.call_args.args[3]
        enviar({"nombre": "Parque del Sur", "descripcion": "Senderos del bosque",
                "ubicacion": "Lota", "entrada": "3000", "estado": "Disponible"}, vista)
        self.assertTrue(any(d.nombre == "Parque del Sur" and d.entrada_clp == 3000
                            for d in self.catalogo.listar_destinos()))

    def test_vendedor_clientes_comprobante_y_perfil(self):
        from presentacion import vista_agente
        self.ingresar("vendedor", self.clave)
        clientes = self.ventana.abrir("Clientes")
        clientes.valor.insert(0, "12.345.678-5")
        clientes.buscar()
        self.assertEqual(len(clientes.tabla.get_children()), 1)
        self.assertIn("Ana Prueba", clientes.aviso.cget("text"))
        with patch.object(vista_agente, "formulario") as dialogo:
            clientes._contacto()
        guardar = dialogo.call_args.args[3]
        self.assertIn("+56911112222", guardar({"telefono": "+56911112222", "correo": "ana@otro.cl"}, None))
        busqueda = self.ventana.abrir("Buscar reserva")
        busqueda.valor.insert(0, self.codigo)
        busqueda.buscar()
        busqueda.tabla.selection_set(busqueda.tabla.get_children()[0])
        with patch.object(vista_agente, "ver_texto") as visor:
            busqueda._comprobante()
        self.assertIn(self.codigo, visor.call_args.args[2])
        perfil = self.ventana.abrir("Mi perfil")
        self.assertIn("Usuario: vendedor", perfil.datos.cget("text"))
        for nombre, valor in zip(perfil.campos, ("incorrecta1", "b2" + self.clave, "b2" + self.clave)):
            perfil.campos[nombre].insert(0, valor)
        perfil.guardar()
        self.assertEqual(perfil.aviso.cget("text"), "La contraseña actual no es correcta.")

    def test_reportes_de_ventas_por_rol(self):
        hoy = date.today().isoformat()
        for nombre, seccion in (("vendedor", "Mis ventas"), ("administrador", "Actividad de vendedores")):
            with self.subTest(nombre=nombre):
                self.ingresar(nombre, self.clave)
                vista = self.ventana.abrir(seccion)
                for entrada in (vista.desde, vista.hasta):
                    entrada.insert(0, hoy)
                vista.consultar()
                self.assertEqual(len(vista.tabla.get_children()), 1)
                self.ventana.cerrar.invoke()

    def test_vendedor_filtra_por_destino_y_precio(self):
        from presentacion import formularios_ventana
        self.ingresar("vendedor", self.clave)
        vista = self.ventana.abrir("Salidas disponibles")
        boton_filtrar = next(w for banda in vista.barra.winfo_children()
                             for w in banda.winfo_children() if w.cget("text") == "Filtrar")
        with patch.object(formularios_ventana, "formulario") as dialogo:
            boton_filtrar.invoke()
        aplicar = dialogo.call_args.args[3]
        datos = {"desde": "2026-01-01", "hasta": "2099-12-31", "cupos": "1", "destino": "", "precio": ""}
        total = len(vista.tabla.get_children())
        self.assertEqual(aplicar(datos, None), f"Salidas disponibles encontradas: {total}.")
        self.assertEqual(aplicar(dict(datos, precio="1"), None), "Salidas disponibles encontradas: 0.")
        self.assertEqual(aplicar(dict(datos, destino="no existe"), None), "Salidas disponibles encontradas: 0.")

