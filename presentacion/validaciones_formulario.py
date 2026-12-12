
"""Validaciones interactivas de los formularios del sistema."""

from dominio.errores import DatosInvalidos
from presentacion.mensajes import mostrar_error


def leer_validado(mensaje, validador, valor_anterior=None):
    """Repite el campo hasta que el dato ingresado sea válido."""

    while True:
        valor = input(mensaje).strip()

        if not valor and valor_anterior is not None:
            valor = valor_anterior

        try:
            validador(valor)
            return valor

        except DatosInvalidos as error:
            mostrar_error(error)
            print("Por favor, inténtalo nuevamente.\n")
