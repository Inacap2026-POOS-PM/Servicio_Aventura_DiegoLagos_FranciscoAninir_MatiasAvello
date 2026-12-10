import re
from dataclasses import dataclass

from dominio.datos_contacto import normalizar_correo, normalizar_nombre, normalizar_telefono
from dominio.errores import DatosInvalidos


def normalizar_rut(valor: str) -> str:
    """Exige el guion y devuelve el RUT validado en su formato interno."""
    texto = valor.strip().upper() if isinstance(valor, str) else ""
    coincidencia = re.fullmatch(r"([0-9]{1,8}|[0-9]{1,2}(?:\.[0-9]{3}){1,2})-([0-9K])", texto)
    if coincidencia is None:
        raise DatosInvalidos("Ingresa el RUT con un guion antes del dígito verificador.")

    cuerpo, digito = coincidencia.groups()
    numero = cuerpo.replace(".", "").lstrip("0")
    if not numero:
        raise DatosInvalidos("Ingresa un RUT válido.")

    total = sum(int(cifra) * (2 + posicion % 6) for posicion, cifra in enumerate(reversed(numero)))
    verificador = "0123456789K"[(11 - total % 11) % 11]
    if digito != verificador:
        raise DatosInvalidos("Ingresa un RUT válido.")
    return numero + digito


@dataclass(frozen=True, repr=False)
class Cliente:
    nombre: str
    apellido: str
    rut: str
    telefono: str
    correo: str
    id_cliente: int | None = None

    def normalizado(self) -> "Cliente":
        correo = normalizar_correo(self.correo)
        if not correo.endswith("@gmail.com"):
            raise DatosInvalidos("El correo del cliente debe terminar en @gmail.com.")

        return Cliente(
            nombre=normalizar_nombre(self.nombre),
            apellido=normalizar_nombre(self.apellido),
            rut=normalizar_rut(self.rut),
            telefono=normalizar_telefono(self.telefono),
            correo=correo,
            id_cliente=self.id_cliente,
        )