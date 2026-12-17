from contextlib import redirect_stdout
from datetime import date, timedelta
from io import StringIO
from unittest.mock import patch

from aplicacion.servicio_reservas import ServicioReservas
from dominio.cliente import Cliente
from dominio.errores import AccesoDenegado
from dominio.usuario import Rol
from presentacion.consola_acceso import _ejecutar_opcion, _mostrar_menu
from scripts.datos_ejemplo import generar_datos
from tests.base_agencia import BaseAgencia


class TestMenus(BaseAgencia):
    def setUp(self):
        super().setUp()
        _, self.salidas = generar_datos(self.base, self.seguridad, self.acceso)
        self.ventas = ServicioReservas(self.acceso, self.seguridad)

    def opcion(self, numero, entradas):
        salida = StringIO()
        actual = self.acceso.actual()
        with patch("builtins.input", side_effect=entradas), redirect_stdout(salida):
            _mostrar_menu(actual, self.clientes, self.ventas, self.catalogo)
            continuar = _ejecutar_opcion(actual, numero, self.usuarios, self.clientes,
                                         self.ventas, self.catalogo)
            self.assertTrue(continuar)
        return salida.getvalue()

    def test_administrar_paquete_y_publicar(self):
        self.cambiar_rol(Rol.ADMINISTRADOR)
        texto = self.opcion("3", ["1", "1,1", "1,2", "Senderos del sur", "Dos recorridos"])
        self.assertIn("Paquete registrado", texto)
        self.assertIn("Senderos del sur", self.opcion("3", ["2"]))
        inicio = date.today() + timedelta(days=190)
        texto = self.opcion("3", ["3","2","1","fecha",str(inicio),str(inicio),
                                  "Punto de encuentro", "10","3000","0","10","25"])
        self.assertIn("20.000 CLP", texto)
        salidas = self.catalogo.filtrar_salidas(inicio, inicio, 10)
        self.assertEqual(len(salidas), 1)
        siguiente = str(inicio + timedelta(days=14))
        texto = self.opcion("3", ["4",str(salidas[0].id_salida),siguiente,siguiente])
        self.assertIn("Salida publicada", texto)
        self.assertEqual(len(self.catalogo.historial_salidas()), 4)
        self.assertIn("Resultado estimado", self.opcion("5", [str(inicio), siguiente]))

    def test_filtro_del_vendedor_por_fecha_y_cupos(self):
        self.cambiar_rol()
        fecha = next(s["inicio"] for s in self.salidas if s["cupo_maximo"] == 10)
        anterior = str(date.fromisoformat(fecha) - timedelta(days=1))
        texto = self.opcion("8", [fecha, anterior, fecha, "10"])
        self.assertIn("La fecha final", texto)
        self.assertIn("Cupos libres: 10 ", texto)
        self.assertNotIn("Cupos libres: 1 ", texto)
        self.assertIn("No hay salidas", self.opcion("8", [fecha, fecha, "11"]))
        dia = date.fromisoformat(fecha)
        with self.assertRaises(AccesoDenegado):
            self.catalogo.filtrar_salidas(dia, dia, 1)

    def test_vender_desde_lista_y_resolver(self):
        self.cambiar_rol()
        rut = "12345678-5"
        self.clientes.registrar(Cliente("Ana","Prueba",rut,"+56900000000","ana@example.invalid"))
        salida = str(next(s["id_salida"] for s in self.salidas if s["cupo_maximo"] == 10))
        texto = self.opcion("5", [])
        self.assertIn("Recorrido y entradas", texto)
        self.assertNotIn("Gestionar guías", texto)
        with self.assertRaises(AccesoDenegado):
            self.catalogo.listar_paquetes()
        texto = self.opcion("3", [rut, salida, "3","2","60000","","","s"])
        self.assertLess(texto.index("Recorrido y entradas"), texto.index("REGISTRAR RESERVA"))
        self.assertIn("Reserva confirmada correctamente", texto)
        codigo = self.ventas.buscar(rut)[0]["codigo"]
        self.assertIn(codigo, self.opcion("6", [rut, "", ""]))
        self.assertIn("20.000 CLP", self.opcion("7", ["2",codigo,"1","Viaja una persona menos","s"]))
        self.assertIn("pendiente", self.opcion("7", ["2",codigo,"2","Petición del cliente","s"]))
        self.entrar("inicial")
        self.assertIn("40.000 CLP", self.opcion("8", ["2","1","s"]))
