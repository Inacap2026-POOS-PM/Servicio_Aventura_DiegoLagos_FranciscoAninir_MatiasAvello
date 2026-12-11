"""Solicitud validada y comprobante de una reserva confirmada."""

import re
from dataclasses import dataclass, field, replace
from uuid import uuid4

from dominio.errores import Conflicto, DatosInvalidos
from dominio.pago import Pago, validar_entero_positivo


class SinCupos(Conflicto):
    """La capacidad restante es insuficiente."""


class SalidaNoDisponible(Conflicto):
    """La salida no existe, no está publicada o ya comenzó."""


class PrecioActualizado(Conflicto):
    """El precio cambió después de mostrar la cotización."""


@dataclass(frozen=True, repr=False)
class SolicitudReserva:
    id_salida: int
    id_cliente: int
    cantidad: int
    precio_unit_clp: int
    pago: Pago
    observaciones: str = ""
    movilizacion: bool | None = None
    # Conservar esta misma solicitud si hay que repetir la confirmación.
    codigo: str = field(default_factory=lambda: "VA-" + uuid4().hex.upper())

    def validada(self):
        for valor in (self.id_salida, self.id_cliente, self.cantidad, self.precio_unit_clp):
            validar_entero_positivo(valor)
        if not isinstance(self.pago, Pago):
            raise DatosInvalidos("Revisa los datos del pago.")
        self.pago.validar_importe(self.cantidad * self.precio_unit_clp)
        if not isinstance(self.observaciones, str) or len(self.observaciones) > 1000:
            raise DatosInvalidos("Revisa las observaciones de la reserva.")
        if any(ord(c) < 32 and c not in "\n\t" for c in self.observaciones):
            raise DatosInvalidos("Revisa las observaciones de la reserva.")
        try:
            self.observaciones.encode("utf-8")
        except UnicodeEncodeError as exc:
            raise DatosInvalidos("Revisa las observaciones de la reserva.") from exc
        if self.movilizacion is not None and type(self.movilizacion) is not bool:
            raise DatosInvalidos("Revisa la opción de movilización.")
        if not isinstance(self.codigo, str) or not re.fullmatch(r"VA-[0-9A-F]{32}", self.codigo):
            raise DatosInvalidos("No se pudo identificar la operación.")
        return replace(self, observaciones=self.observaciones.strip())


@dataclass(frozen=True)
class Cotizacion:
    id_salida: int
    cantidad: int
    precio_unit_clp: int
    cupos_disponibles: int

    @property
    def total_clp(self):
        return self.cantidad * self.precio_unit_clp


@dataclass(frozen=True)
class Reserva:
    id_reserva: int
    codigo: str
    id_salida: int
    id_cliente: int
    id_vendedor: int
    cantidad_inicial: int
    precio_unit_clp: int
    fecha: str
    estado: str

    @property
    def total_clp(self):
        return self.cantidad_inicial * self.precio_unit_clp