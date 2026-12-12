
"""Pruebas de recuperación controlada ante HTTP 401."""

import base64
import json
import secrets
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory

import httpx

from cryptography.fernet import Fernet

from infraestructura.conexion_supabase import ConexionSupabase
from infraestructura.seguridad import Seguridad
from infraestructura.sincronizador_supabase import (
    INTERVALO_CICLO,
    SincronizadorSupabase,
)

from sqlite.conexion_sql import ConexionSQL


class TestRecuperacionHTTP401(unittest.TestCase):

    def setUp(self):
        """Prepara una instalación aislada de pruebas."""

        temporal = TemporaryDirectory()

        self.addCleanup(temporal.cleanup)

        ruta_bd = (
            Path(temporal.name)
            / "prueba_http.sqlite3"
        )

        self.base = ConexionSQL(ruta_bd)
        self.base.inicializar()

        self.seguridad = Seguridad(
            Fernet.generate_key(),
            base64.urlsafe_b64encode(
                secrets.token_bytes(32)
            ),
        )

      
        # Tokens ficticios generados para cada prueba.
        # Conservan la estructura requerida por el transporte.

        self.token_inicial = ".".join(
            secrets.token_urlsafe(32)
            for _ in range(3)
        )

        self.token_nuevo = ".".join(
            secrets.token_urlsafe(32)
            for _ in range(3)
        )


        self.refresh_inicial = secrets.token_urlsafe(32)
        self.refresh_nuevo = secrets.token_urlsafe(32)

        self.modo = "recuperacion_exitosa"

        self.peticiones = []
        self.catalogos = []
        self.intentos_catalogo = 0

        # Reloj controlado para comprobar los intervalos
        # sin tener que esperar 30 segundos reales.

        self.ahora = 1000

        transporte = httpx.MockTransport(
            self.responder_http
        )

        self.remoto = ConexionSupabase(
            url="https://prueba.supabase.co",
            clave="sb_publishable_prueba",
            transporte=transporte,
        )

        self.sincronizador = SincronizadorSupabase(
            self.base,
            self.seguridad,
            self.remoto,
            reloj=lambda: self.ahora,
        )

        self.addCleanup(
            self.sincronizador.detener
        )

        self.sincronizador.vincular(
            "prueba@example.invalid",
            "A1" + secrets.token_urlsafe(24),
        )

        self.assertEqual(
            self.sincronizador.estado,
            "listo",
        )

    def responder_http(self, solicitud):
        """Controla exclusivamente las respuestas HTTP de prueba."""

        self.assertEqual(
            solicitud.method,
            "POST",
        )

        ruta = solicitud.url.path

        datos = json.loads(
            solicitud.content
        )

        if ruta == "/auth/v1/token":

            tipo = solicitud.url.params.get(
                "grant_type"
            )

            if tipo == "password":

                self.peticiones.append(
                    "autenticacion"
                )

                return httpx.Response(
                    200,
                    json={
                        "access_token": self.token_inicial,
                        "refresh_token": self.refresh_inicial,
                        "expires_in": 3600,
                    },
                )

            if tipo == "refresh_token":

                self.peticiones.append(
                    "renovacion"
                )

                self.assertEqual(
                    datos["refresh_token"],
                    self.refresh_inicial,
                )

                if self.modo == "renovacion_rechazada":

                    return httpx.Response(
                        401,
                        json={
                            "message": "Invalid refresh token"
                        },
                    )

                return httpx.Response(
                    200,
                    json={
                        "access_token": self.token_nuevo,
                        "refresh_token": self.refresh_nuevo,
                        "expires_in": 3600,
                    },
                )

        if ruta == "/rest/v1/rpc/av_vincular_equipo":

            self.peticiones.append(
                "vinculacion"
            )

            self.assertEqual(
                solicitud.headers.get("Authorization"),
                f"Bearer {self.token_inicial}",
            )

            return httpx.Response(
                200,
                json={
                    "vinculado": True,
                    "origen": datos["p_origen"],
                },
            )

        if ruta == "/rest/v1/rpc/av_sincronizar_catalogo":

            self.peticiones.append(
                "catalogo"
            )

            self.intentos_catalogo += 1

            self.catalogos.append(
                datos["p_datos"]
            )

            if self.intentos_catalogo == 1:

                self.assertEqual(
                    solicitud.headers.get("Authorization"),
                    f"Bearer {self.token_inicial}",
                )

                return httpx.Response(
                    401,
                    json={
                        "code": "PGRST301",
                        "message": "Unauthorized",
                    },
                )

            self.assertEqual(
                solicitud.headers.get("Authorization"),
                f"Bearer {self.token_nuevo}",
            )

            if self.modo == "401_persistente":

                return httpx.Response(
                    401,
                    json={
                        "code": "PGRST301",
                        "message": "Unauthorized",
                    },
                )

            return httpx.Response(
                200,
                json={
                    "actualizado": True,
                },
            )

        self.fail(
            "Se produjo una petición HTTP no esperada."
        )

    def provocar_primer_401(self):
        """Comprueba el rechazo y la programación del reintento."""

        resultado = self.sincronizador.sincronizar()

        self.assertFalse(resultado)

        self.assertEqual(
            self.sincronizador.estado,
            "pendiente",
        )

        self.assertEqual(
            self.intentos_catalogo,
            1,
        )

        self.assertNotIn(
            "renovacion",
            self.peticiones,
        )

        print("\nHTTP 401 inicial: detectado.")
        print("Sincronización pendiente: correcto.")

        peticiones_anteriores = list(
            self.peticiones
        )

        # No debe reintentar inmediatamente.

        self.assertFalse(
            self.sincronizador.sincronizar()
        )

        self.ahora += INTERVALO_CICLO - 1

        self.assertFalse(
            self.sincronizador.sincronizar()
        )

        self.assertEqual(
            self.peticiones,
            peticiones_anteriores,
        )

        print("Reintento inmediato: evitado.")

        # Alcanzar el siguiente ciclo programado.

        self.ahora += 1

    def test_recuperacion_exitosa(self):
        """Comprueba la renovación y recuperación de sesión."""

        print("\n--- RECUPERACIÓN EXITOSA ---")

        self.provocar_primer_401()

        resultado = self.sincronizador.sincronizar()

        self.assertTrue(resultado)

        self.assertEqual(
            self.sincronizador.estado,
            "al_dia",
        )

        self.assertEqual(
            self.peticiones,
            [
                "autenticacion",
                "vinculacion",
                "catalogo",
                "renovacion",
                "catalogo",
            ],
        )

        self.assertEqual(
            self.catalogos[0],
            self.catalogos[1],
        )

        # Consultar el refresh token almacenado realmente
        # en SQLite y verificar su protección.

        with self.base.transaccion(False) as con:

            configuracion = (
                self.sincronizador.repo.configuracion(con)
            )

            refresh_cifrado = configuracion[
                "refresh_cif"
            ]

            self.assertEqual(
                configuracion["vinculada"],
                1,
            )

        self.assertNotEqual(
            refresh_cifrado,
            self.refresh_nuevo,
        )

        self.assertEqual(
            self.seguridad.descifrar(
                refresh_cifrado
            ),
            self.refresh_nuevo,
        )

        print("Token de acceso renovado: correcto.")
        print("Refresh token actualizado y cifrado: correcto.")
        print("Catálogo reenviado sin cambios: correcto.")
        print("Sincronización recuperada: correcto.")

    def test_401_persistente(self):
        """Comprueba que no existan reintentos infinitos."""

        print("\n--- HTTP 401 PERSISTENTE ---")

        self.modo = "401_persistente"

        self.provocar_primer_401()

        resultado = self.sincronizador.sincronizar()

        self.assertFalse(resultado)

        self.assertEqual(
            self.sincronizador.estado,
            "requiere_vinculacion",
        )

        self.assertEqual(
            self.peticiones.count("renovacion"),
            1,
        )

        self.assertEqual(
            self.intentos_catalogo,
            2,
        )

        peticiones_anteriores = list(
            self.peticiones
        )

        self.ahora += 600

        self.assertFalse(
            self.sincronizador.sincronizar()
        )

        self.assertEqual(
            self.peticiones,
            peticiones_anteriores,
        )

        print("Segundo HTTP 401: detectado.")
        print("Reintentos adicionales: bloqueados.")
        print("Vinculación requerida: correcto.")

    def test_renovacion_rechazada(self):
        """Comprueba el rechazo de un refresh token inválido."""

        print("\n--- RENOVACIÓN RECHAZADA ---")

        self.modo = "renovacion_rechazada"

        self.provocar_primer_401()

        resultado = self.sincronizador.sincronizar()

        self.assertFalse(resultado)

        self.assertEqual(
            self.sincronizador.estado,
            "requiere_vinculacion",
        )

        self.assertEqual(
            self.intentos_catalogo,
            1,
        )

        self.assertEqual(
            self.peticiones.count("renovacion"),
            1,
        )

        peticiones_anteriores = list(
            self.peticiones
        )

        self.ahora += 600

        self.assertFalse(
            self.sincronizador.sincronizar()
        )

        self.assertEqual(
            self.peticiones,
            peticiones_anteriores,
        )

        print("Renovación rechazada: detectada.")
        print("Envíos posteriores: bloqueados.")
        print("Vinculación requerida: correcto.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
