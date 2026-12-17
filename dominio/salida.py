"""Salida programada de un paquete y cálculo de su precio (RN02)."""

from dataclasses import dataclass, replace
from datetime import date
from fractions import Fraction

from dominio.destino import (
    Destino,
    normalizar_ubicacion_destino,
    validar_entrada_clp,
)
from dominio.errores import DatosInvalidos
from dominio.guia import validar_intervalo
from dominio.pago import MAX_ENTERO_SQLITE, validar_entero_positivo


def validar_gasto_clp(valor):
    """Un gasto puede ser cero, pero no negativo ni con decimales."""
    if type(valor) is not int or not 0 <= valor <= MAX_ENTERO_SQLITE:
        raise DatosInvalidos(
            "Los gastos deben ser números enteros mayores o iguales a cero."
        )


def validar_margen(valor):
    """Con 100 % o más, la fórmula dividiría por cero o por un negativo."""
    if type(valor) not in (int, float) or not 0 <= valor < 100:
        raise DatosInvalidos(
            "El margen debe ser igual o mayor a 0 % y menor a 100 %."
        )


@dataclass(frozen=True)
class Salida:
    """Fecha, capacidad y costos con que se ofrece un paquete."""

    inicio: date
    termino: date
    lugar: str
    cupo_maximo: int
    gasto_var_clp: int
    gasto_fijo_clp: int
    pax_previstos: int
    margen_pct: float
    # La completa el catálogo con la suma de los destinos del paquete.
    entradas_clp: int = 0
    estado: str = "publicada"
    id_salida: int | None = None

    def _validar_costos(self):
        validar_entrada_clp(self.entradas_clp)
        validar_gasto_clp(self.gasto_var_clp)
        validar_gasto_clp(self.gasto_fijo_clp)
        validar_margen(self.margen_pct)
        validar_entero_positivo(self.cupo_maximo)
        validar_entero_positivo(self.pax_previstos)
        if self.pax_previstos > self.cupo_maximo:
            raise DatosInvalidos(
                "Los pasajeros previstos no pueden superar el cupo máximo."
            )

    def normalizado(self, hoy: date) -> "Salida":
        """Valida fechas, lugar, cupos y costos antes de programarla."""
        validar_intervalo(self.inicio, self.termino)
        if self.inicio <= hoy:
            raise DatosInvalidos("La salida debe comenzar después de hoy.")
        self._validar_costos()
        return replace(self, lugar=normalizar_ubicacion_destino(self.lugar))

    def calcular_precio(self) -> int:
        """Devuelve el precio por persona en pesos enteros."""
        self._validar_costos()

        # Paso 1: cuánto cuesta llevar a una persona.
        # Fraction conserva el valor exacto; solo se redondea al final.
        costo = (
            self.entradas_clp
            + self.gasto_var_clp
            + Fraction(self.gasto_fijo_clp, self.pax_previstos)
        )

        # Paso 2: el margen es un porcentaje del precio de venta,
        # por eso se divide por (1 - margen) en vez de sumarlo al costo.
        margen = Fraction(str(self.margen_pct)) / 100
        precio = costo / (1 - margen)

        # Paso 3: redondear al peso más cercano (0,5 sube).
        precio_clp = int(precio + Fraction(1, 2))

        if not 1 <= precio_clp <= MAX_ENTERO_SQLITE:
            raise DatosInvalidos(
                "Revisa los costos: no se pudo obtener un precio válido."
            )
        return precio_clp


@dataclass(frozen=True)
class SalidaCatalogo:
    """Salida del catálogo con entradas incluidas y precio fijado al publicarla."""

    id_salida: int
    paquete: str
    # Incluye la entrada de cada destino para mostrarla al cliente (RN02).
    destinos: tuple[Destino, ...]
    inicio: date
    termino: date
    lugar: str
    precio_clp: int
    cupo_maximo: int
    cupos_vendidos: int
    estado: str
    paquete_activo: bool
    entradas_clp: int

    def cupos_disponibles(self) -> int:
        """Capacidad menos cupos vendidos vigentes; mínimo cero (RN03)."""
        return max(0, self.cupo_maximo - self.cupos_vendidos)

    def estado_actual(self, hoy: date) -> str:
        """RF27: estado derivado de la publicación, el recorrido, la fecha y los cupos.
        No se guarda: así nunca queda desactualizado."""
        if (self.estado != "publicada" or not self.paquete_activo or not self.destinos
                or not all(d.disponible for d in self.destinos)):
            return "retirada de venta"
        if self.termino < hoy:
            return "finalizada"
        if self.inicio <= hoy:
            return "en curso"
        return "agotada" if self.cupos_disponibles() == 0 else "disponible"

    def se_puede_vender(self, hoy: date) -> bool:
        """Publicada, con recorrido disponible, fecha futura y cupos libres (RF07 y RN06)."""
        return self.estado_actual(hoy) == "disponible"
