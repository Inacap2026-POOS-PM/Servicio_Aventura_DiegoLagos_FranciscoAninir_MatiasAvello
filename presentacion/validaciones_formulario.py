
"""Validaciones interactivas de los formularios del sistema."""

from dominio.errores import DatosInvalidos
from presentacion.mensajes import mostrar_error


class FormularioCancelado(Exception):
    """Indica que el usuario canceló voluntariamente un formulario."""


def leer_validado(
    mensaje,
    validador,
    valor_anterior=None,
    *,
    cancelable=False,
    cancelacion="0",
):
    """Repite un campo hasta recibir un dato válido."""

    while True:

        if cancelable:
            print(
                f"\n{cancelacion}. Cancelar y volver al menú"
            )

        valor = input(mensaje).strip()

        if cancelable and valor == cancelacion:
            raise FormularioCancelado()

        if not valor and valor_anterior is not None:
            valor = valor_anterior

        try:
            validador(valor)
            return valor

        except DatosInvalidos as error:
            mostrar_error(error)

            print(
                "Por favor, inténtalo nuevamente.\n"
            )
