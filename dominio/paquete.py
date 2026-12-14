"""Paquete turístico: un recorrido formado por uno o más destinos."""

from dataclasses import dataclass, replace

from dominio.destino import (
    Destino,
    normalizar_descripcion_destino,
    normalizar_nombre_destino,
)
from dominio.errores import DatosInvalidos
from dominio.pago import validar_entero_positivo


@dataclass(frozen=True)
class Paquete:
    """El orden de los destinos es el orden en que se visitan."""

    nombre: str
    descripcion: str
    destinos: tuple[Destino, ...] = ()
    activo: bool = True
    id_paquete: int | None = None

    def agregar_destino(self, destino: Destino) -> "Paquete":
        """Devuelve un paquete nuevo con el destino al final."""
        return replace(self, destinos=(*self.destinos, destino))

    def calcular_entradas(self) -> int:
        """Costo base (RN01): suma de las entradas de sus destinos."""
        return sum(destino.entrada_clp for destino in self.destinos)

    def normalizado(self) -> "Paquete":
        """Valida el paquete antes de guardarlo."""
        if self.id_paquete is not None:
            validar_entero_positivo(self.id_paquete)
        if type(self.activo) is not bool:
            raise DatosInvalidos("Selecciona un estado válido.")
        if not self.destinos:
            raise DatosInvalidos("El paquete necesita al menos un destino.")
        ids = [destino.id_destino for destino in self.destinos]
        if len(set(ids)) != len(ids):
            raise DatosInvalidos("No repitas un destino en el mismo paquete.")
        return replace(
            self,
            nombre=normalizar_nombre_destino(self.nombre),
            descripcion=normalizar_descripcion_destino(self.descripcion),
        )

    def exigir_destinos_disponibles(self) -> None:
        """Un recorrido con destinos retirados no se puede ofrecer."""
        if not all(destino.disponible for destino in self.destinos):
            raise DatosInvalidos("El paquete incluye un destino retirado.")
