
"""Contrato abstracto para las personas del sistema."""

from abc import ABC, abstractmethod


class Persona(ABC):
    """Define el comportamiento común de las personas."""

    @abstractmethod
    def tipo(self) -> str:
        """Identifica el tipo de persona dentro del sistema."""

        raise NotImplementedError
