
"""Pruebas de abstracción, herencia y polimorfismo."""

import unittest

from dominio.cliente import Cliente
from dominio.persona import Persona
from dominio.usuario import Rol, Usuario


class TestPersona(unittest.TestCase):

    def test_clase_abstracta(self):
        """Comprueba que una clase abstracta no pueda instanciarse."""

        with self.assertRaises(TypeError):

            Persona()

        print("\nClase abstracta: correcta.")

    def test_herencia_y_polimorfismo(self):
        """Comprueba la herencia y el comportamiento polimórfico."""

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

        personas: list[Persona] = [
            usuario,
            cliente,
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
            ["usuario", "cliente"],
        )

        # Comprobar que los permisos existentes
        # se mantienen después de aplicar herencia.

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

        # Comprobar que la normalización del cliente
        # sigue funcionando correctamente.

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

        print("\nHerencia: correcta.")
        print(f"Polimorfismo: {tipos}")
        print("Control de permisos: correcto.")
        print("Normalización del cliente: correcta.")
        print("Comportamiento existente: conservado.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
