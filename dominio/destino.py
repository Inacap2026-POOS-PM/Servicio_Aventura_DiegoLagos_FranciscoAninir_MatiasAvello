
"""Entidad y validaciones de destinos turísticos."""

from dataclasses import dataclass, replace

from dominio.errores import DatosInvalidos
from dominio.pago import (
    MAX_ENTERO_SQLITE,
    validar_entero_positivo,
)


def _normalizar_texto(valor, campo, maximo):
    """Valida texto sin caracteres de control."""

    if not isinstance(valor, str):
        raise DatosInvalidos(
            f"Ingresa un valor válido para {campo}."
        )

    texto = valor.strip()

    if not 1 <= len(texto) <= maximo:
        raise DatosInvalidos(
            f"{campo.capitalize()} debe contener "
            f"entre 1 y {maximo} caracteres."
        )

    if not texto.isprintable():
        raise DatosInvalidos(
            f"{campo.capitalize()} contiene caracteres no válidos."
        )

    return texto


def normalizar_nombre_destino(valor: str) -> str:
    return _normalizar_texto(valor, "nombre", 120)


def normalizar_descripcion_destino(valor: str) -> str:
    return _normalizar_texto(valor, "descripción", 1000)


def normalizar_ubicacion_destino(valor: str) -> str:
    return _normalizar_texto(valor, "ubicación", 200)


def validar_entrada_clp(valor: int) -> int:
    """Admite entradas gratuitas y precios enteros positivos."""

    if (
        type(valor) is not int
        or not 0 <= valor <= MAX_ENTERO_SQLITE
    ):
        raise DatosInvalidos(
            "El costo de entrada debe ser un número "
            "entero mayor o igual a cero."
        )

    return valor


@dataclass(frozen=True)
class Destino:
    """Representa un destino del catálogo turístico."""

    nombre: str
    descripcion: str
    ubicacion: str
    entrada_clp: int
    disponible: bool = True
    id_destino: int | None = None

    def normalizado(self) -> "Destino":
        """Devuelve una entidad validada y normalizada."""

        if self.id_destino is not None:
            validar_entero_positivo(self.id_destino)

        if type(self.disponible) is not bool:
            raise DatosInvalidos(
                "Selecciona un estado de disponibilidad válido."
            )

        return replace(
            self,
            nombre=normalizar_nombre_destino(
                self.nombre
            ),
            descripcion=normalizar_descripcion_destino(
                self.descripcion
            ),
            ubicacion=normalizar_ubicacion_destino(
                self.ubicacion
            ),
            entrada_clp=validar_entrada_clp(
                self.entrada_clp
            ),
        )
