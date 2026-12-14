"""Pruebas del precio por persona (H07, RN02)."""

import unittest
from dataclasses import replace
from datetime import date

from dominio.errores import DatosInvalidos
from dominio.salida import Salida


def crear_salida(**cambios):
    """Salida ficticia: entradas $12.000, gastos $3.000 y margen 25 %."""
    salida = Salida(
        inicio=date(2027, 1, 15),
        termino=date(2027, 1, 15),
        lugar="Plaza de prueba",
        cupo_maximo=10,
        entradas_clp=12_000,
        gasto_var_clp=3_000,
        gasto_fijo_clp=0,
        pax_previstos=10,
        margen_pct=25.0,
    )
    return replace(salida, **cambios)


class TestPrecio(unittest.TestCase):

    def test_ejemplo_rn02(self):
        self.assertEqual(crear_salida().calcular_precio(), 20_000)

    def test_gasto_fijo_se_reparte(self):
        # Ejemplo de RF14: $10.000 fijos entre 10 pasajeros.
        salida = crear_salida(gasto_var_clp=2_000, gasto_fijo_clp=10_000)
        self.assertEqual(salida.calcular_precio(), 20_000)

    def test_margen_cero_cobra_el_costo(self):
        self.assertEqual(crear_salida(margen_pct=0).calcular_precio(), 15_000)

    def test_redondeo_al_peso(self):
        # Costo, margen y precio esperado.
        casos = (
            (10_000, 30, 14_286),  # 14.285,71 sube
            (10_000, 10, 11_111),  # 11.111,11 baja
            (1, 60, 3),            # 2,5 exacto sube
        )
        for costo, margen, esperado in casos:
            with self.subTest(costo=costo, margen=margen):
                salida = crear_salida(
                    entradas_clp=costo, gasto_var_clp=0, margen_pct=margen
                )
                precio = salida.calcular_precio()
                self.assertEqual(precio, esperado)
                self.assertIs(type(precio), int)

    def test_margen_invalido(self):
        for margen in (-1, 100, 150, float("nan"), "25", None, True):
            with self.subTest(margen=margen):
                with self.assertRaises(DatosInvalidos):
                    crear_salida(margen_pct=margen).calcular_precio()

    def test_costos_invalidos(self):
        casos = (
            {"entradas_clp": -1},
            {"gasto_var_clp": -1},
            {"gasto_fijo_clp": 1.5},
            {"pax_previstos": 0},
            {"pax_previstos": 11},
            {"entradas_clp": 0, "gasto_var_clp": 0},
        )
        for cambios in casos:
            with self.subTest(cambios=cambios):
                with self.assertRaises(DatosInvalidos):
                    crear_salida(**cambios).calcular_precio()


if __name__ == "__main__":
    unittest.main()
