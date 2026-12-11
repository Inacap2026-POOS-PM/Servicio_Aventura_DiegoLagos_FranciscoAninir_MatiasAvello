"""Pago completo en pesos enteros; no contiene datos bancarios."""

from dataclasses import dataclass

from dominio.errores import DatosInvalidos

MAX_ENTERO_SQLITE = 2**63 - 1
MEDIOS_PAGO = frozenset({"efectivo", "debito", "credito", "transferencia"})


def validar_entero_positivo(valor):
    # bool es una subclase de int: no debe aceptarse como cantidad ni dinero.
    if type(valor) is not int or not 1 <= valor <= MAX_ENTERO_SQLITE:
        raise DatosInvalidos("Revisa los datos de la operación.")


class PagoIncompleto(DatosInvalidos):
    """El importe no coincide exactamente con el total de la compra."""


@dataclass(frozen=True)
class Pago:
    monto_clp: int
    medio: str

    def validar_importe(self, total_clp):
        validar_entero_positivo(total_clp)
        validar_entero_positivo(self.monto_clp)
        if not isinstance(self.medio, str) or self.medio not in MEDIOS_PAGO:
            raise DatosInvalidos("Selecciona un medio de pago disponible.")
        if self.monto_clp != total_clp:
            raise PagoIncompleto("El pago debe coincidir con el total de la reserva.")