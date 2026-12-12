
"""Protección de contraseñas, datos sensibles y claves locales."""

import base64
import hashlib
import hmac
import os
import secrets
from pathlib import Path

import bcrypt
from cryptography.fernet import Fernet, InvalidToken
from dotenv import dotenv_values

from dominio.errores import Configuracion
from dominio.usuario import validar_contrasena


class Seguridad:

    def __init__(self, cifrado, indice):
        try:
            self._cifrador = Fernet(cifrado)

            self._clave_indice = base64.b64decode(
                indice,
                altchars=b"-_",
                validate=True,
            )

            if (
                len(self._clave_indice) != 32
                or self._clave_indice
                == base64.urlsafe_b64decode(cifrado)
            ):
                raise ValueError(
                    "Se requieren claves independientes."
                )

        except (ValueError, TypeError) as error:
            raise Configuracion(
                "Las claves locales no son válidas. "
                "Revisa la configuración del equipo."
            ) from error

    @classmethod
    def cargar(cls, carpeta):
        """Carga las claves privadas de la instalación."""

        ruta = Path(carpeta) / ".env"

        try:
            config = (
                dotenv_values(ruta, interpolate=False)
                if ruta.is_file()
                else {}
            )

        except (OSError, UnicodeError) as error:
            raise Configuracion(
                "No se pudo leer la configuración privada del equipo."
            ) from error

        cifrado = (
            os.getenv("AVENTURA_CLAVE_CIFRADO")
            or config.get("AVENTURA_CLAVE_CIFRADO")
        )

        indice = (
            os.getenv("AVENTURA_CLAVE_INDICE")
            or config.get("AVENTURA_CLAVE_INDICE")
        )

        if not cifrado or not indice:
            raise Configuracion(
                "Falta configurar el equipo. "
                "En una instalación existente, "
                "recupera sus claves originales."
            )

        return cls(cifrado, indice)

    @staticmethod
    def preparar_entorno(carpeta, ruta_bd):
        """Genera claves privadas únicamente en instalaciones nuevas."""

        ruta = Path(carpeta) / ".env"

        if (
            ruta.exists()
            or os.getenv("AVENTURA_CLAVE_CIFRADO")
            or os.getenv("AVENTURA_CLAVE_INDICE")
        ):
            return

        if Path(ruta_bd).exists():
            raise Configuracion(
                "Ya existe una base local. "
                "Recupera sus claves originales antes de continuar."
            )

        try:
            descriptor = os.open(
                ruta,
                os.O_WRONLY | os.O_CREAT | os.O_EXCL,
                0o600,
            )

            with os.fdopen(
                descriptor,
                "w",
                encoding="utf-8",
            ) as archivo:

                archivo.write(
                    "AVENTURA_CLAVE_CIFRADO="
                    + Fernet.generate_key().decode("ascii")
                    + "\n"
                )

                indice = base64.urlsafe_b64encode(
                    secrets.token_bytes(32)
                ).decode("ascii")

                archivo.write(
                    "AVENTURA_CLAVE_INDICE="
                    + indice
                    + "\n"
                )

        except FileExistsError:
            # Otro proceso acaba de crear la configuración.
            return

        except OSError as error:
            raise Configuracion(
                "No se pudo crear la configuración privada. "
                "Revisa los permisos del equipo."
            ) from error

    @staticmethod
    def hashear(clave):
        """Valida y genera un hash bcrypt con sal aleatoria."""

        datos = validar_contrasena(clave)

        return bcrypt.hashpw(
            datos,
            bcrypt.gensalt(rounds=12),
        ).decode("ascii")

    @staticmethod
    def verificar(clave, hash_guardado):
        """Comprueba una contraseña sin recuperar su valor original."""

        if not isinstance(clave, str):
            return False

        try:
            datos = clave.encode("utf-8")

        except UnicodeEncodeError:
            return False

        if not datos or len(datos) > 72:
            return False

        try:
            return bcrypt.checkpw(
                datos,
                hash_guardado.encode("ascii"),
            )

        except (ValueError, UnicodeError) as error:
            raise Configuracion(
                "No se pudo verificar el acceso. "
                "Solicita ayuda al responsable."
            ) from error

    def cifrar(self, texto):
        """Protege datos que necesitan recuperarse posteriormente."""

        return self._cifrador.encrypt(
            texto.encode("utf-8")
        ).decode("ascii")

    def descifrar(self, token):
        """Recupera datos protegidos mediante la clave original."""

        try:
            return self._cifrador.decrypt(
                token.encode("ascii")
            ).decode("utf-8")

        except (InvalidToken, UnicodeError) as error:
            raise Configuracion(
                "No se pudieron leer los datos protegidos. "
                "Revisa las claves originales."
            ) from error

    def indice(self, campo, valor_normalizado):
        """Genera un índice HMAC-SHA256 para búsquedas protegidas."""

        mensaje = (
            campo + "\0" + valor_normalizado
        ).encode("utf-8")

        return hmac.new(
            self._clave_indice,
            mensaje,
            hashlib.sha256,
        ).hexdigest()
