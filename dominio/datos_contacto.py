
"""Validaciones y normalización de datos de contacto."""

import re

from dominio.errores import DatosInvalidos


def normalizar_nombre(valor: str) -> str:
    """Valida nombres y apellidos sin permitir números."""

    nombre = valor.strip() if isinstance(valor, str) else ""

    if not 1 <= len(nombre) <= 120:
        raise DatosInvalidos(
            "Ingresa un nombre o apellido de entre "
            "1 y 120 caracteres."
        )

    if not re.fullmatch(
        r"[^\W\d_]+(?:[ '\-’][^\W\d_]+)*",
        nombre,
    ) or not all(
        caracter.isalpha() or caracter in " -'’"
        for caracter in nombre
    ):
        raise DatosInvalidos(
            "El nombre o apellido solo puede contener "
            "letras, espacios, guiones y apóstrofes."
        )

    return nombre


def normalizar_telefono(valor: str) -> str:
    """Valida y normaliza teléfonos chilenos."""

    telefono = re.sub(
        r"[ ()-]",
        "",
        valor.strip() if isinstance(valor, str) else "",
    )

    if re.fullmatch(r"[2-9]\d{8}", telefono, flags=re.ASCII):
        telefono = "+56" + telefono

    if not re.fullmatch(r"\+56[2-9]\d{8}", telefono, flags=re.ASCII):
        raise DatosInvalidos(
            "Ingresa un teléfono chileno de nueve dígitos, "
            "por ejemplo +56912345678."
        )

    return telefono


def normalizar_correo(valor: str) -> str:
    """Valida y normaliza el formato del correo electrónico."""

    correo = valor.strip().lower() if isinstance(valor, str) else ""

    local, separador, dominio = correo.partition("@")

    etiqueta = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"

    valido = (
        separador
        and len(local) <= 64
        and len(correo) <= 254
        and re.fullmatch(
            r"[a-z0-9_+%'-]+(?:\.[a-z0-9_+%'-]+)*",
            local,
        )
        and re.fullmatch(
            rf"{etiqueta}(?:\.{etiqueta})+",
            dominio,
        )
    )

    if not valido:
        raise DatosInvalidos(
            "Ingresa un correo con nombre, dominio y extensión."
        )

    return correo
