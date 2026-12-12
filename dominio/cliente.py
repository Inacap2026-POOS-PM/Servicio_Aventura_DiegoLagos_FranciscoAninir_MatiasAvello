
"""Entidad y validaciones de clientes."""

import re

from dataclasses import dataclass

from dominio.datos_contacto import (
    normalizar_correo,
    normalizar_nombre,
    normalizar_telefono,
)

from dominio.errores import DatosInvalidos
from dominio.persona import Persona


def normalizar_rut(valor: str) -> str:
    """Exige el guion y devuelve el RUT en su formato interno."""

    texto = (
        valor.strip().upper()
        if isinstance(valor, str)
        else ""
    )

    coincidencia = re.fullmatch(
        r"(\d{1,8}|\d{1,2}(?:\.\d{3}){1,2})-([\dK])",
        texto,
        flags=re.ASCII,
    )

    if coincidencia is None:

        raise DatosInvalidos(
            "Ingresa el RUT con un guion "
            "antes del dígito verificador."
        )

    cuerpo, digito = coincidencia.groups()

    numero = cuerpo.replace(".", "").lstrip("0")

    if not numero:

        raise DatosInvalidos(
            "Ingresa un RUT válido."
        )

    total = sum(
        int(cifra) * (2 + posicion % 6)
        for posicion, cifra in enumerate(
            reversed(numero)
        )
    )

    verificador = "0123456789K"[
        (11 - total % 11) % 11
    ]

    if digito != verificador:

        raise DatosInvalidos(
            "El dígito verificador del RUT es incorrecto."
        )

    return numero + digito


def normalizar_correo_cliente(valor: str) -> str:
    """Valida el correo y exige el dominio Gmail."""

    correo = normalizar_correo(valor)

    if not correo.endswith("@gmail.com"):

        raise DatosInvalidos(
            "El correo del cliente debe terminar en @gmail.com."
        )

    return correo


@dataclass(frozen=True, repr=False)
class Cliente(Persona):
    """Representa la ficha de un cliente del sistema."""

    nombre: str
    apellido: str
    rut: str
    telefono: str
    correo: str

    id_cliente: int | None = None

    def tipo(self) -> str:
        """Identifica una ficha de cliente."""

        return "cliente"

    def normalizado(self) -> "Cliente":
        """Valida y normaliza todos los datos del cliente."""

        return Cliente(
            nombre=normalizar_nombre(self.nombre),
            apellido=normalizar_nombre(self.apellido),
            rut=normalizar_rut(self.rut),
            telefono=normalizar_telefono(self.telefono),
            correo=normalizar_correo_cliente(self.correo),
            id_cliente=self.id_cliente,
        )
