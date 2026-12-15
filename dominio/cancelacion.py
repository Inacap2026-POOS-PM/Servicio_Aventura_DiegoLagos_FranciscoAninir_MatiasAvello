from dataclasses import dataclass

from dominio.errores import DatosInvalidos
from dominio.pago import validar_entero_positivo
from dominio.reserva import normalizar_observaciones


@dataclass(frozen=True, repr=False)
class Cancelacion:
    cantidad: int
    motivo: str

    def validar(self, activos):
        validar_entero_positivo(self.cantidad)
        if self.cantidad > activos:
            raise DatosInvalidos("La cantidad supera los cupos activos.")
        motivo = normalizar_observaciones(self.motivo)
        if not motivo or not motivo.isprintable():
            raise DatosInvalidos("Ingresa el motivo de la solicitud en una línea.")
        return motivo

    def es_total(self, activos):
        return self.cantidad == activos