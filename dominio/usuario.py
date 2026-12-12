
"""Entidades y validaciones de usuarios."""

import re

from dataclasses import dataclass
from enum import Enum

from dominio.datos_contacto import (
    normalizar_correo,
    normalizar_nombre,
    normalizar_telefono,
)

from dominio.errores import DatosInvalidos
from dominio.persona import Persona


def normalizar_usuario(valor: str) -> str:
    """Valida y normaliza el nombre de usuario."""

    usuario = (
        valor.strip().lower()
        if isinstance(valor, str)
        else ""
    )

    if not re.fullmatch(
        r"[a-z0-9_.-]{3,40}",
        usuario,
    ):

        raise DatosInvalidos(
            "El usuario debe tener entre 3 y 40 caracteres "
            "y solo puede contener letras sin tilde, números, "
            "puntos, guiones o guiones bajos."
        )

    return usuario


def validar_contrasena(clave: str) -> bytes:
    """Valida la contraseña antes de generar su hash."""

    if (
        not isinstance(clave, str)
        or len(clave) < 8
        or not any(c.isalpha() for c in clave)
        or not any(c.isdigit() for c in clave)
    ):

        raise DatosInvalidos(
            "La contraseña debe tener al menos ocho caracteres, "
            "una letra y un número."
        )

    try:

        datos = clave.encode("utf-8")

    except UnicodeEncodeError as error:

        raise DatosInvalidos(
            "La contraseña contiene un carácter no válido."
        ) from error

    if len(datos) > 72:

        raise DatosInvalidos(
            "La contraseña supera el máximo "
            "de 72 bytes en UTF-8."
        )

    return datos


class Rol(str, Enum):
    """Roles autorizados dentro del sistema."""

    SUPERADMINISTRADOR = "superadministrador"
    ADMINISTRADOR = "administrador"
    VENDEDOR = "vendedor"


@dataclass(frozen=True)
class Usuario(Persona):
    """Representa una cuenta de usuario del sistema."""

    id_usuario: int
    nombre_usuario: str
    rol: Rol
    activo: bool

    def tipo(self) -> str:
        """Identifica una cuenta de usuario."""

        return "usuario"

    def puede_administrar_cuentas(self) -> bool:
        """Comprueba si puede administrar otras cuentas."""

        return (
            self.activo
            and self.rol is Rol.SUPERADMINISTRADOR
        )


@dataclass(frozen=True, repr=False)
class DatosCuenta:
    """Contiene los datos necesarios para gestionar una cuenta."""

    nombre_usuario: str
    nombre: str
    telefono: str
    correo: str

    def normalizados(self) -> "DatosCuenta":
        """Valida y normaliza los datos de la cuenta."""

        return DatosCuenta(
            normalizar_usuario(self.nombre_usuario),
            normalizar_nombre(self.nombre),
            normalizar_telefono(self.telefono),
            normalizar_correo(self.correo),
        )
