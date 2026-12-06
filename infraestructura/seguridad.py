import base64
import hashlib
import hmac
import os
import secrets
from pathlib import Path

import bcrypt
from cryptography.fernet import Fernet, InvalidToken
from dotenv import dotenv_values

from dominio.errores import Configuracion, DatosInvalidos


class Seguridad:
    def __init__(self, cifrado, indice):
        try:
            self._cifrador = Fernet(cifrado)
            self._clave_indice = base64.b64decode(indice, altchars=b"-_", validate=True)
            if len(self._clave_indice) != 32 or self._clave_indice == base64.urlsafe_b64decode(cifrado):
                raise ValueError("claves independientes requeridas")
        except (ValueError, TypeError) as exc:
            raise Configuracion("Las claves locales no son válidas. Revisa la configuración del equipo.") from exc

    @classmethod
    def cargar(cls, carpeta):
        ruta = Path(carpeta) / ".env"
        try:
            config = dotenv_values(ruta, interpolate=False) if ruta.is_file() else {}
        except (OSError, UnicodeError) as exc:
            raise Configuracion("No se pudo leer la configuración privada del equipo.") from exc
        cifrado = os.getenv("AVENTURA_CLAVE_CIFRADO") or config.get("AVENTURA_CLAVE_CIFRADO")
        indice = os.getenv("AVENTURA_CLAVE_INDICE") or config.get("AVENTURA_CLAVE_INDICE")
        if not cifrado or not indice:
            raise Configuracion("Falta configurar el equipo. En una instalación existente, recupera sus claves originales.")
        return cls(cifrado, indice)

    @staticmethod
    def preparar_entorno(carpeta, ruta_bd):
        ruta = Path(carpeta) / ".env"
        if ruta.exists() or os.getenv("AVENTURA_CLAVE_CIFRADO") or os.getenv("AVENTURA_CLAVE_INDICE"):
            return
        if Path(ruta_bd).exists():
            raise Configuracion("Ya existe una base local. Recupera sus claves originales antes de continuar.")
        try:
            descriptor = os.open(ruta, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(descriptor, "w", encoding="utf-8") as archivo:
                archivo.write("AVENTURA_CLAVE_CIFRADO=" + Fernet.generate_key().decode() + "\n")
                indice = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode()
                archivo.write("AVENTURA_CLAVE_INDICE=" + indice + "\n")
        except FileExistsError:
            return  # Otro proceso acaba de crear la configuración.
        except OSError as exc:
            raise Configuracion("No se pudo crear la configuración privada. Revisa los permisos del equipo.") from exc

    @staticmethod
    def hashear(clave):
        if not isinstance(clave, str) or len(clave) < 8 or not any(c.isalpha() for c in clave) or not any(c.isdigit() for c in clave):
            raise DatosInvalidos("La contraseña debe tener al menos ocho caracteres, una letra y un número.")
        try:
            datos = clave.encode("utf-8")
        except UnicodeEncodeError as exc:
            raise DatosInvalidos("La contraseña contiene un carácter que no puede guardarse.") from exc
        if len(datos) > 72:
            raise DatosInvalidos("La contraseña supera el máximo de 72 bytes en UTF-8.")
        return bcrypt.hashpw(datos, bcrypt.gensalt(rounds=12)).decode("ascii")

    @staticmethod
    def verificar(clave, hash_guardado):
        if not isinstance(clave, str):
            return False
        try:
            datos = clave.encode("utf-8")
        except UnicodeEncodeError:
            return False
        if not datos or len(datos) > 72:
            return False
        try:
            return bcrypt.checkpw(datos, hash_guardado.encode("ascii"))
        except (ValueError, UnicodeError) as exc:
            raise Configuracion("No se pudo verificar el acceso. Solicita ayuda al responsable.") from exc

    def cifrar(self, texto):
        return self._cifrador.encrypt(texto.encode("utf-8")).decode("ascii")

    def descifrar(self, token):
        try:
            return self._cifrador.decrypt(token.encode("ascii")).decode("utf-8")
        except (InvalidToken, UnicodeError) as exc:
            raise Configuracion("No se pudieron leer los datos protegidos. Revisa las claves originales.") from exc

    def indice(self, campo, valor_normalizado):
        mensaje = (campo + "\0" + valor_normalizado).encode("utf-8")
        return hmac.new(self._clave_indice, mensaje, hashlib.sha256).hexdigest()