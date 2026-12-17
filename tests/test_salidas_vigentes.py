"""Pruebas de las salidas que se pueden vender (H08)."""

import base64
import json
import secrets
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from cryptography.fernet import Fernet

from aplicacion.servicio_acceso import ServicioAcceso
from aplicacion.servicio_catalogo import ServicioCatalogo
from aplicacion.servicio_clientes import ServicioClientes
from aplicacion.servicio_reservas import ServicioReservas
from aplicacion.servicio_usuarios import ServicioUsuarios
from dominio.cliente import Cliente
from dominio.destino import Destino
from dominio.errores import AccesoDenegado, Conflicto, DatosInvalidos
from dominio.guia import DIAS_SEMANA
from dominio.pago import Pago
from dominio.reserva import SolicitudReserva
from dominio.salida import Salida
from dominio.usuario import DatosCuenta, Rol
from infraestructura.seguridad import Seguridad
from sqlite.conexion_sql import ConexionSQL


class TestSalidasVigentes(unittest.TestCase):

    def setUp(self):
        temporal = TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.base = ConexionSQL(Path(temporal.name) / "prueba.sqlite3")
        self.base.inicializar()
        seguridad = Seguridad(
            Fernet.generate_key(),
            base64.urlsafe_b64encode(secrets.token_bytes(32)),
        )
        self.hoy = date(2026, 12, 14)
        self.acceso = ServicioAcceso(self.base)
        usuarios = ServicioUsuarios(self.acceso, seguridad)
        self.clave = "A1" + secrets.token_urlsafe(24)
        usuarios.crear_superadministrador(
            DatosCuenta("admin_prueba", "Administrador Prueba",
                        "+56900000001", "admin@example.invalid"),
            self.clave,
        )
        self.entrar("admin_prueba")
        usuarios.crear_usuario(
            DatosCuenta("vendedor_prueba", "Vendedor Prueba",
                        "+56900000002", "vendedor@example.invalid"),
            Rol.VENDEDOR,
            self.clave,
        )
        self.catalogo = ServicioCatalogo(self.acceso, hoy=lambda: self.hoy)
        self.reservas = ServicioReservas(
            self.acceso, seguridad, hoy=lambda: self.hoy
        )
        self.clientes = ServicioClientes(self.acceso, seguridad)
        mina = self.catalogo.registrar_destino(
            Destino("Mina de prueba", "Ficticio", "Lota", 5_000)
        )
        museo = self.catalogo.registrar_destino(
            Destino("Museo de prueba", "Ficticio", "Concepción", 7_000)
        )
        self.paquete = self.catalogo.crear_paquete(
            "Ruta de prueba", "Ficticio", [museo, mina]
        )
        with self.base.transaccion() as con:
            self.guia = self.catalogo.repo.guias.insertar(con, {
                "nombre_cif": "x", "telefono_cif": "x", "correo_cif": "x",
                "dias_habilitados": json.dumps(DIAS_SEMANA),
            })
        # Se programan en desorden: la lista debe salir por fecha.
        self.segunda = self.programar(date(2027, 1, 20))
        self.primera = self.programar(date(2027, 1, 10))

    def entrar(self, usuario):
        self.acceso.iniciar_sesion(usuario, self.clave)

    def programar(self, dia):
        return self.catalogo.programar_salida(
            self.paquete, self.guia,
            Salida(
                inicio=dia, termino=dia, lugar="Plaza de prueba",
                cupo_maximo=10, gasto_var_clp=2_000, gasto_fijo_clp=10_000,
                pax_previstos=10, margen_pct=25,
            ),
        )

    def vender(self, id_salida, cantidad):
        cliente = self.clientes.registrar(Cliente(
            "Cliente", "Prueba", "12.345.678-5",
            "+56900000003", "cliente.prueba@example.invalid",
        ))
        return self.reservas.confirmar(SolicitudReserva(
            id_salida=id_salida, id_cliente=cliente, cantidad=cantidad,
            precio_unit_clp=20_000, pago=Pago(cantidad * 20_000, "efectivo"),
        ))

    def ejecutar(self, consulta, *valores):
        with self.base.transaccion() as con:
            con.execute(consulta, valores)

    def vigentes(self):
        """Además comprueba que reservar aplique la misma regla."""
        self.entrar("vendedor_prueba")
        ids = [s.id_salida for s in self.catalogo.listar_salidas_vigentes()]
        for id_salida in (self.primera, self.segunda):
            if id_salida in ids:
                self.reservas.cotizar(id_salida, 1)
            else:
                with self.assertRaises(Conflicto):
                    self.reservas.cotizar(id_salida, 1)
        return ids

    def historial(self):
        self.entrar("admin_prueba")
        return [s.id_salida for s in self.catalogo.historial_salidas()]

    def test_retiro_bloquea_nuevas_ventas_y_conserva_la_anterior(self):
        destino = self.catalogo.listar_destinos()[0]
        self.entrar("vendedor_prueba")
        venta = self.vender(self.primera, 1)
        precio = self.reservas.cotizar(self.primera, 1).precio_unit_clp
        solicitud = SolicitudReserva(
            self.primera, venta.id_cliente, 1, precio, Pago(precio, "efectivo")
        )
        self.entrar("admin_prueba")
        self.catalogo.retirar_destino(destino.id_destino)
        self.assertEqual(self.vigentes(), [])
        with self.assertRaises(Conflicto):
            self.reservas.confirmar(solicitud)
        self.assertEqual(self.reservas.buscar(venta.codigo)[0]["activos"], 1)
        self.entrar("admin_prueba")
        historial = self.catalogo.historial_salidas()
        self.assertEqual([s.cupos_vendidos for s in historial], [1, 0])
        with self.base.transaccion(False) as con:
            self.assertEqual(con.execute("SELECT COUNT(*) FROM pago").fetchone()[0], 1)
            self.assertEqual(con.execute("SELECT COUNT(*) FROM reserva").fetchone()[0], 1)

    def test_muestra_datos_para_vender_en_orden(self):
        self.assertEqual(self.vigentes(), [self.primera, self.segunda])
        salida = self.catalogo.listar_salidas_vigentes()[0]
        self.assertEqual(salida.paquete, "Ruta de prueba")
        self.assertEqual(
            [(d.nombre, d.entrada_clp) for d in salida.destinos],
            [("Museo de prueba", 7_000), ("Mina de prueba", 5_000)],
        )
        self.assertEqual(salida.inicio, date(2027, 1, 10))
        self.assertEqual(salida.cupos_disponibles(), 10)
        self.assertEqual(salida.precio_clp, 20_000)

    def test_agotada_solo_queda_en_historial(self):
        self.entrar("vendedor_prueba")
        self.vender(self.primera, 10)
        self.assertEqual(self.vigentes(), [self.segunda])
        self.assertEqual(self.historial(), [self.primera, self.segunda])

    def test_iniciada_o_vencida_solo_queda_en_historial(self):
        for dia in (date(2027, 1, 10), date(2027, 1, 11)):
            with self.subTest(dia=dia):
                self.hoy = dia
                self.assertEqual(self.vigentes(), [self.segunda])
                self.assertEqual(
                    self.historial(), [self.primera, self.segunda]
                )

    def test_solo_cancelacion_aprobada_devuelve_cupos(self):
        self.entrar("vendedor_prueba")
        reserva = self.vender(self.primera, 10)
        self.ejecutar("""
            INSERT INTO cancelacion (
                id_reserva, solicitado_por, cantidad, tipo, estado, motivo_cif
            ) SELECT id_reserva, id_vendedor, 2, 'parcial', 'pendiente', 'x'
            FROM reserva WHERE codigo = ?
        """, reserva.codigo)
        self.assertEqual(self.vigentes(), [self.segunda])
        self.ejecutar("UPDATE cancelacion SET estado = 'aprobada'")
        self.assertEqual(self.vigentes(), [self.primera, self.segunda])
        salida = self.catalogo.listar_salidas_vigentes()[0]
        self.assertEqual(salida.cupos_disponibles(), 2)

    def test_no_publicada_o_paquete_retirado_no_se_ofrece(self):
        self.ejecutar(
            "UPDATE salida SET estado = 'cerrada' WHERE id_salida = ?",
            self.primera,
        )
        self.assertEqual(self.vigentes(), [self.segunda])
        self.ejecutar("UPDATE paquete SET activo = 0")
        self.assertEqual(self.vigentes(), [])

    def leer(self, consulta, *valores):
        with self.base.transaccion(escritura=False) as con:
            return [tuple(fila) for fila in con.execute(consulta, valores)]

    def test_reutilizar_no_cambia_las_ventas_anteriores(self):
        self.entrar("vendedor_prueba")
        self.vender(self.primera, 10)
        consultas = (
            f"SELECT * FROM salida WHERE id_salida = {self.primera}",
            "SELECT * FROM reserva",
            "SELECT * FROM pago",
        )
        antes = [self.leer(consulta) for consulta in consultas]
        self.entrar("admin_prueba")
        self.hoy = date(2027, 2, 1)  # La salida anterior ya venció.
        museo = self.leer(
            "SELECT id_destino FROM destino WHERE nombre LIKE 'Museo%'"
        )[0][0]
        self.catalogo.modificar_destino(
            museo, Destino("Museo de prueba", "Ficticio", "Concepción", 10_000)
        )
        nueva = self.catalogo.reutilizar_salida(
            self.primera, date(2027, 2, 10), date(2027, 2, 11)
        )
        self.assertEqual(
            [self.leer(consulta) for consulta in consultas], antes
        )
        # (5.000 + 10.000 + 2.000 + 1.000) / 0,75 = 24.000
        condiciones = "id_paquete, id_guia, lugar, cupo_maximo, margen_pct"
        consulta = f"SELECT {condiciones} FROM salida WHERE id_salida = ?"
        self.assertEqual(
            self.leer(consulta, nueva), self.leer(consulta, self.primera)
        )
        self.entrar("vendedor_prueba")
        salida, = self.catalogo.listar_salidas_vigentes()
        self.assertEqual(salida.id_salida, nueva)
        self.assertEqual(salida.precio_clp, 24_000)
        self.assertEqual(salida.cupos_disponibles(), 10)

    def test_historial_de_una_salida_pasada(self):
        self.entrar("vendedor_prueba")
        compra = self.vender(self.primera, 2)
        self.hoy = date(2027, 1, 15)
        disponibles = self.catalogo.listar_salidas_vigentes()
        self.assertEqual([s.id_salida for s in disponibles], [self.segunda])
        historial = self.reservas.buscar("12345678-5")
        self.assertEqual(historial, self.reservas.buscar(compra.codigo))
        self.assertEqual(len(historial), 1)
        fila = historial[0]
        self.assertEqual(fila["id_salida"], self.primera)
        self.assertEqual((fila["activos"], fila["monto_clp"]), (2, 40_000))

    def test_tarifa_actual_no_reemplaza_el_total_publicado(self):
        museo = self.leer(
            "SELECT id_destino FROM destino WHERE nombre LIKE 'Museo%'"
        )[0][0]
        self.catalogo.modificar_destino(
            museo, Destino("Museo de prueba", "Ficticio", "Concepción", 10_000)
        )
        self.entrar("vendedor_prueba")
        salida = self.catalogo.listar_salidas_vigentes()[0]
        self.assertEqual(sum(d.entrada_clp for d in salida.destinos), 15_000)
        self.assertEqual(salida.entradas_clp, 12_000)
        self.assertEqual(salida.precio_clp, 20_000)
        self.assertEqual(self.reservas.cotizar(salida.id_salida, 1).precio_unit_clp, 20_000)

    def test_fechas_invalidas_del_filtro(self):
        self.entrar("vendedor_prueba")
        for filtros in ({"desde": "2027-01-01"}, {"hasta": False}):
            with self.subTest(filtros=filtros), self.assertRaises(DatosInvalidos):
                self.catalogo.listar_salidas_vigentes(**filtros)

    def test_filtra_por_destino_y_precio(self):
        self.entrar("vendedor_prueba")
        precio = self.catalogo.listar_salidas_vigentes()[0].precio_clp
        casos = (({"destino": " MINA "}, [self.primera, self.segunda]),
                 ({"destino": "playa"}, []),
                 ({"precio_max": precio}, [self.primera, self.segunda]),
                 ({"precio_max": precio - 1}, []))
        for filtros, esperado in casos:
            with self.subTest(filtros=filtros):
                salidas = self.catalogo.listar_salidas_vigentes(**filtros)
                self.assertEqual([s.id_salida for s in salidas], esperado)
        with self.assertRaises(DatosInvalidos):
            self.catalogo.listar_salidas_vigentes(precio_max=0)

    def test_filtra_por_fecha_y_cupos(self):
        self.entrar("vendedor_prueba")
        self.vender(self.primera, 7)  # Quedan 3 cupos.
        casos = (
            ({}, [self.primera, self.segunda]),
            ({"desde": date(2027, 1, 11)}, [self.segunda]),
            ({"hasta": date(2027, 1, 10)}, [self.primera]),
            ({"cupos": 3}, [self.primera, self.segunda]),
            ({"cupos": 4}, [self.segunda]),
            ({"hasta": date(2027, 1, 10), "cupos": 4}, []),
        )
        for filtros, esperado in casos:
            with self.subTest(filtros=filtros):
                salidas = self.catalogo.listar_salidas_vigentes(**filtros)
                self.assertEqual([s.id_salida for s in salidas], esperado)
        for filtros in ({"cupos": 0}, {"desde": date(2027, 2, 1),
                                       "hasta": date(2027, 1, 1)}):
            with self.subTest(filtros=filtros):
                with self.assertRaises(DatosInvalidos):
                    self.catalogo.listar_salidas_vigentes(**filtros)

    def test_permisos(self):
        with self.assertRaises(AccesoDenegado):
            self.catalogo.listar_salidas_vigentes()
        self.entrar("vendedor_prueba")
        with self.assertRaises(AccesoDenegado):
            self.catalogo.historial_salidas()


if __name__ == "__main__":
    unittest.main()


class TestEstadoActual(unittest.TestCase):
    """RF27: el estado de la salida se deriva de la fecha, el recorrido y los cupos."""

    def salida(self, vendidos=0, activo=True, inicio=date(2027, 1, 10), termino=date(2027, 1, 12)):
        from dominio.destino import Destino
        from dominio.salida import SalidaCatalogo
        return SalidaCatalogo(1, "Paquete", (Destino("Mina", "Ficticio", "Lota", 5_000),),
                              inicio, termino, "Plaza", 20_000, 10, vendidos, "publicada", activo, 5_000)

    def test_estados_derivados(self):
        casos = ((self.salida(), date(2027, 1, 1), "disponible"),
                 (self.salida(vendidos=10), date(2027, 1, 1), "agotada"),
                 (self.salida(), date(2027, 1, 11), "en curso"),
                 (self.salida(), date(2027, 1, 13), "finalizada"),
                 (self.salida(activo=False), date(2027, 1, 1), "retirada de venta"))
        for salida, hoy, esperado in casos:
            with self.subTest(esperado=esperado):
                self.assertEqual(salida.estado_actual(hoy), esperado)
                self.assertEqual(salida.se_puede_vender(hoy), esperado == "disponible")
