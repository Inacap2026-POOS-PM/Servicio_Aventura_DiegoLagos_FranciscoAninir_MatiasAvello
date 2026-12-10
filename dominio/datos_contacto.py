import re

from dominio.errores import DatosInvalidos


def normalizar_nombre(valor: str) -> str:
    nombre = valor.strip() if isinstance(valor, str) else ""
    if not 1 <= len(nombre) <= 120 or not nombre.isprintable() or not any(c.isalpha() for c in nombre):
        raise DatosInvalidos("Ingresa un nombre válido de hasta 120 caracteres.")
    return nombre


def normalizar_telefono(valor: str) -> str:
    telefono = re.sub(r"[ ()-]", "", (valor.strip() if isinstance(valor, str) else ""))
    if re.fullmatch(r"[2-9][0-9]{8}", telefono):
        telefono = "+56" + telefono
    if not re.fullmatch(r"\+56[2-9][0-9]{8}", telefono):
        raise DatosInvalidos("Ingresa un teléfono chileno de nueve dígitos, por ejemplo +56912345678.")
    return telefono


def normalizar_correo(valor: str) -> str:
    correo = valor.strip().lower() if isinstance(valor, str) else ""
    local, separador, dominio = correo.partition("@")
    etiqueta = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
    valido = (separador and len(local) <= 64 and len(correo) <= 254
              and re.fullmatch(r"[a-z0-9_+%'-]+(?:\.[a-z0-9_+%'-]+)*", local)
              and re.fullmatch(rf"{etiqueta}(?:\.{etiqueta})+", dominio))
    if not valido:
        raise DatosInvalidos("Ingresa un correo con nombre, dominio y extensión.")
    return correo