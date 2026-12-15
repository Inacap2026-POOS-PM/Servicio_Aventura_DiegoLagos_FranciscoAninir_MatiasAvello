from dataclasses import dataclass


@dataclass(frozen=True)
class Devolucion:
    monto_clp: int
    medio: str
    cupos_activos: int