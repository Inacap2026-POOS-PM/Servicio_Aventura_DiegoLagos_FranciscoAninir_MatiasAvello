
"""Pruebas de abstracción, herencia y polimorfismo."""

import unittest

from dataclasses import replace
from datetime import date

from dominio.cliente import Cliente
from dominio.errores import DatosInvalidos
from dominio.guia import DIAS_SEMANA, Guia
from dominio.persona import Persona
from dominio.usuario import Rol, Usuario


class TestPersona(unittest.TestCase):

    def crear_guia(self):
        """Construye una entidad ficticia para las pruebas."""

        return Guia(
            nombre="Guía de Prueba",
            telefono="+56900000002",
            correo="guia@example.invalid",
            dias_habilitados=DIAS_SEMANA,
        )

    def test_clase_abstracta(self):
        """Comprueba que Persona no pueda instanciarse."""

        with self.assertRaises(TypeError):

            Persona()

        print("\nClase abstracta: correcta.")

    def test_herencia_y_polimorfismo(self):
        """Comprueba el comportamiento de las tres subclases."""

        usuario = Usuario(
            id_usuario=1,
            nombre_usuario="usuario_prueba",
            rol=Rol.VENDEDOR,
            activo=True,
        )

        cliente = Cliente(
            nombre="Cliente",
            apellido="Prueba",
            rut="12.345.678-5",
            telefono="+56900000001",
            correo="cliente.prueba@gmail.com",
        )

        guia = self.crear_guia()

        personas: list[Persona] = [
            usuario,
            cliente,
            guia,
        ]

        for persona in personas:

            self.assertIsInstance(
                persona,
                Persona,
            )

        tipos = [
            persona.tipo()
            for persona in personas
        ]

        self.assertEqual(
            tipos,
            [
                "usuario",
                "cliente",
                "guia",
            ],
        )

        self.assertFalse(
            usuario.puede_administrar_cuentas()
        )

        superadministrador = Usuario(
            id_usuario=2,
            nombre_usuario="admin_prueba",
            rol=Rol.SUPERADMINISTRADOR,
            activo=True,
        )

        self.assertTrue(
            superadministrador.puede_administrar_cuentas()
        )

        cuenta_inactiva = Usuario(
            id_usuario=3,
            nombre_usuario="admin_inactivo",
            rol=Rol.SUPERADMINISTRADOR,
            activo=False,
        )

        self.assertFalse(
            cuenta_inactiva.puede_administrar_cuentas()
        )

        normalizado = cliente.normalizado()

        self.assertIsInstance(
            normalizado,
            Persona,
        )

        self.assertEqual(
            normalizado.tipo(),
            "cliente",
        )

        self.assertEqual(
            normalizado.rut,
            "123456785",
        )

        self.assertEqual(
            normalizado.telefono,
            "+56900000001",
        )

        self.assertEqual(
            normalizado.correo,
            "cliente.prueba@gmail.com",
        )

        self.assertEqual(
            guia.normalizado().tipo(),
            "guia",
        )

        print("\nHerencia: correcta.")
        print(f"Polimorfismo: {tipos}")
        print("Control de permisos: correcto.")
        print("Normalización del cliente: correcta.")
        print("Comportamiento existente: conservado.")

    def test_validacion_datos_guia(self):
        """Comprueba la normalización y el rechazo de datos."""

        guia = replace(
            self.crear_guia(),
            nombre="  Guía de Prueba  ",
            telefono="900000002",
            correo="GUIA@EXAMPLE.INVALID",
            dias_habilitados=(
                "VIERNES",
                " lunes ",
            ),
        )

        normalizado = guia.normalizado()

        self.assertEqual(
            normalizado.nombre,
            "Guía de Prueba",
        )

        self.assertEqual(
            normalizado.telefono,
            "+56900000002",
        )

        self.assertEqual(
            normalizado.correo,
            "guia@example.invalid",
        )

        self.assertEqual(
            normalizado.dias_habilitados,
            (
                "lunes",
                "viernes",
            ),
        )

        # La representación no debe mostrar
        # automáticamente los datos personales.

        representacion = repr(normalizado)

        for valor in (
            normalizado.nombre,
            normalizado.telefono,
            normalizado.correo,
        ):

            self.assertNotIn(
                valor,
                representacion,
            )

        casos_invalidos = (
            {"nombre": "Guia123"},
            {"telefono": "123"},
            {"correo": "correo-invalido"},
            {"dias_habilitados": ()},
            {"dias_habilitados": ("festivo",)},
            {
                "dias_habilitados": (
                    "lunes",
                    "lunes",
                ),
            },
            {"dias_habilitados": "lunes"},
            {"dias_habilitados": (1,)},
            {"id_guia": 0},
            {"id_guia": -1},
            {"id_guia": True},
        )

        for cambios in casos_invalidos:

            with self.subTest(cambios=cambios):

                invalido = replace(
                    guia,
                    **cambios,
                )

                with self.assertRaises(DatosInvalidos):

                    invalido.normalizado()

        print("\nValidaciones del guía: correctas.")
        print("Datos inválidos: rechazados.")
        print("Representación de datos: protegida.")

    def test_disponibilidad_guia(self):
        """Comprueba días habilitados y fechas incompatibles."""

        guia = self.crear_guia().normalizado()

        lunes = date(2027, 1, 4)
        martes = date(2027, 1, 5)
        miercoles = date(2027, 1, 6)
        jueves = date(2027, 1, 7)
        viernes = date(2027, 1, 8)

        ocupaciones = [
            (lunes, miercoles),
        ]

        # Un intervalo que comienza cuando termina
        # otra salida también se considera solapado.

        self.assertFalse(
            guia.esta_libre(
                miercoles,
                jueves,
                ocupaciones,
            )
        )

        self.assertFalse(
            guia.esta_libre(
                martes,
                martes,
                ocupaciones,
            )
        )

        self.assertFalse(
            guia.esta_libre(
                lunes,
                viernes,
                ocupaciones,
            )
        )

        self.assertTrue(
            guia.esta_libre(
                jueves,
                viernes,
                ocupaciones,
            )
        )

        guia_limitado = replace(
            guia,
            dias_habilitados=(
                "lunes",
                "martes",
            ),
        ).normalizado()

        self.assertTrue(
            guia_limitado.esta_libre(
                lunes,
                martes,
                [],
            )
        )

        self.assertFalse(
            guia_limitado.esta_libre(
                lunes,
                miercoles,
                [],
            )
        )

        self.assertFalse(
            guia_limitado.esta_libre(
                date(2027, 1, 4),
                date(2027, 12, 31),
                [],
            )
        )

        # Intervalo largo con todos los días habilitados.

        self.assertTrue(
            guia.esta_libre(
                date(2027, 1, 4),
                date(2027, 12, 31),
                [],
            )
        )

        with self.assertRaises(DatosInvalidos):

            guia.esta_libre(
                viernes,
                lunes,
                [],
            )

        with self.assertRaises(DatosInvalidos):

            guia.esta_libre(
                lunes,
                martes,
                [(viernes, jueves)],
            )

        with self.assertRaises(DatosInvalidos):

            guia.esta_libre(
                lunes,
                martes,
                None,
            )

        print("\nControl de fechas: correcto.")
        print("Solapamiento de salidas: detectado.")
        print("Días no habilitados: rechazados.")
        print("Disponibilidad del guía: correcta.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
