
"""Entidad de dominio y validaciones de guías."""

from dataclasses import dataclass, replace
from datetime import date, timedelta

from dominio.datos_contacto import (
    normalizar_nombre,
    normalizar_telefono,
    normalizar_correo,
)
from dominio.errores import DatosInvalidos
from dominio.pago import validar_entero_positivo
from dominio.persona import Persona


DIAS_SEMANA = (
    "lunes",
    "martes",
    "miércoles",
    "jueves",
    "viernes",
    "sábado",
    "domingo",
)


def normalizar_dias_habilitados(
    valores,
) -> tuple[str, ...]:
    """Valida y ordena los días disponibles del guía."""

    if not isinstance(valores, (list, tuple)):
        raise DatosInvalidos(
            "Selecciona los días disponibles del guía."
        )

    if not 1 <= len(valores) <= 7:
        raise DatosInvalidos(
            "Selecciona entre uno y siete días."
        )

    dias = set()

    for valor in valores:

        if not isinstance(valor, str):
            raise DatosInvalidos(
                "Selecciona un día válido."
            )

        dia = valor.strip().lower()

        if dia not in DIAS_SEMANA:
            raise DatosInvalidos(
                "Selecciona un día válido."
            )

        if dia in dias:
            raise DatosInvalidos(
                "No se permiten días duplicados."
            )

        dias.add(dia)

    return tuple(
        dia
        for dia in DIAS_SEMANA
        if dia in dias
    )


def validar_intervalo(
    inicio: date,
    fin: date,
) -> None:
    """Comprueba que un intervalo de fechas sea válido."""

    if (
        type(inicio) is not date
        or type(fin) is not date
        or fin < inicio
    ):
        raise DatosInvalidos(
            "Revisa las fechas de la salida."
        )


@dataclass(frozen=True, repr=False)
class Guia(Persona):
    """Representa un guía turístico y su disponibilidad."""

    nombre: str
    telefono: str
    correo: str
    dias_habilitados: tuple[str, ...]
    id_guia: int | None = None

    def tipo(self) -> str:
        """Identifica el tipo de persona."""

        return "guia"

    def normalizado(self) -> "Guia":
        """Valida y normaliza los datos del guía."""

        if self.id_guia is not None:
            validar_entero_positivo(
                self.id_guia
            )

        return replace(
            self,
            nombre=normalizar_nombre(
                self.nombre
            ),
            telefono=normalizar_telefono(
                self.telefono
            ),
            correo=normalizar_correo(
                self.correo
            ),
            dias_habilitados=normalizar_dias_habilitados(
                self.dias_habilitados
            ),
        )

    def esta_libre(
        self,
        inicio: date,
        fin: date,
        ocupaciones: list | tuple,
    ) -> bool:
        """Comprueba días habilitados y fechas ocupadas."""

        validar_intervalo(
            inicio,
            fin,
        )

        dias = normalizar_dias_habilitados(
            self.dias_habilitados
        )

        if not isinstance(
            ocupaciones,
            (list, tuple),
        ):
            raise DatosInvalidos(
                "No se pudo comprobar la agenda del guía."
            )

        # Comprobar los intervalos previamente asignados.
        # Las fechas inicial y final son inclusivas.

        for intervalo in ocupaciones:

            if (
                not isinstance(intervalo, (list, tuple))
                or len(intervalo) != 2
            ):
                raise DatosInvalidos(
                    "No se pudo comprobar la agenda del guía."
                )

            ocupado_inicio, ocupado_fin = intervalo

            validar_intervalo(
                ocupado_inicio,
                ocupado_fin,
            )

            if (
                inicio <= ocupado_fin
                and fin >= ocupado_inicio
            ):
                return False

        # La disponibilidad semanal se repite cada siete
        # días. No es necesario recorrer intervalos largos.

        cantidad_dias = min(
            7,
            (fin - inicio).days + 1,
        )

        for desplazamiento in range(cantidad_dias):

            fecha = inicio + timedelta(
                days=desplazamiento
            )

            dia = DIAS_SEMANA[
                fecha.weekday()
            ]

            if dia not in dias:
                return False

        return True
