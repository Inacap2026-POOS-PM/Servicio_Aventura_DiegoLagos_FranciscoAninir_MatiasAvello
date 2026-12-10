import re
from dataclasses import dataclass
from enum import Enum

from dominio.datos_contacto import normalizar_correo, normalizar_nombre, normalizar_telefono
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
        nombre = normalizar_nombre(self.nombre)
        telefono = normalizar_telefono(self.telefono)
        correo = normalizar_correo(self.correo)
        return DatosCuenta(usuario, nombre, telefono, correo)