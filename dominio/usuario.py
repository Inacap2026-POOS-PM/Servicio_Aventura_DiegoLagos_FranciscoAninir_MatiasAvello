import re
from dataclasses import dataclass
from enum import Enum

from dominio.errores import DatosInvalidos


class Rol(str, Enum):
    SUPERADMINISTRADOR = "superadministrador"
    ADMINISTRADOR = "administrador"
    VENDEDOR = "vendedor"


@dataclass(frozen=True)
class Usuario:
    id_usuario: int
    nombre_usuario: str
    rol: Rol
    activo: bool

    def puede_administrar_cuentas(self):
        return self.activo and self.rol is Rol.SUPERADMINISTRADOR


@dataclass(frozen=True, repr=False)
class DatosCuenta:
    nombre_usuario: str
    nombre: str
    telefono: str
    correo: str

    def normalizados(self):
        if not all(isinstance(x, str) for x in (self.nombre_usuario, self.nombre, self.telefono, self.correo)):
            raise DatosInvalidos("Completa los datos de la cuenta.")
        usuario = self.nombre_usuario.strip().lower()
        if not re.fullmatch(r"[a-z0-9_.-]{3,40}", usuario):
            raise DatosInvalidos("Usa de 3 a 40 letras, números, puntos, guiones o guiones bajos para el usuario.")
        nombre = self.nombre.strip()
        if not 1 <= len(nombre) <= 120 or not nombre.isprintable() or not any(c.isalpha() for c in nombre):
            raise DatosInvalidos("Ingresa un nombre válido de hasta 120 caracteres.")
        telefono = re.sub(r"[ ()-]", "", self.telefono.strip())
        if re.fullmatch(r"[2-9][0-9]{8}", telefono):
            telefono = "+56" + telefono
        if not re.fullmatch(r"\+56[2-9][0-9]{8}", telefono):
            raise DatosInvalidos("Ingresa un teléfono chileno de nueve dígitos, por ejemplo +56912345678.")
        correo = self.correo.strip().lower()
        local, separador, dominio = correo.partition("@")
        etiqueta = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
        valido = (separador and len(local) <= 64 and len(correo) <= 254
                  and re.fullmatch(r"[a-z0-9_+%'-]+(?:\.[a-z0-9_+%'-]+)*", local)
                  and re.fullmatch(rf"{etiqueta}(?:\.{etiqueta})+", dominio))
        if not valido:
            raise DatosInvalidos("Ingresa un correo con nombre, dominio y extensión.")
        return DatosCuenta(usuario, nombre, telefono, correo)