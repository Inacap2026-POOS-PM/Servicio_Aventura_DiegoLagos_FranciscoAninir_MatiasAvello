
import os
import sys
import warnings
from getpass import getpass, GetPassWarning

from dominio.errores import Configuracion


def leer_contrasena(mensaje="Contraseña: "):
    """Lee una contraseña sin mostrar su contenido."""

    if not sys.stdin.isatty():
        raise Configuracion("Utiliza una terminal interactiva.")

    if sys.version_info >= (3, 14):
        with warnings.catch_warnings():
            warnings.simplefilter("error", GetPassWarning)
            try:
                return getpass(mensaje, echo_char="*")
            except GetPassWarning:
                raise Configuracion(
                    "No se puede ocultar la contraseña."
                ) from None

    if os.name != "nt":
        with warnings.catch_warnings():
            warnings.simplefilter("error", GetPassWarning)
            try:
                return getpass(mensaje)
            except GetPassWarning:
                raise Configuracion(
                    "No se puede ocultar la contraseña."
                ) from None

    import msvcrt

    caracteres = []
    print(mensaje, end="", flush=True)

    try:
        while True:
            tecla = msvcrt.getwch()

            if tecla in ("\r", "\n"):
                return "".join(caracteres)

            if tecla == "\x03":
                raise KeyboardInterrupt

            if tecla == "\b":
                if caracteres:
                    caracteres.pop()
                    print("\b \b", end="", flush=True)

            elif tecla in ("\x00", "\xe0"):
                msvcrt.getwch()

            elif tecla.isprintable():
                caracteres.append(tecla)
                print("*", end="", flush=True)

    finally:
        print()
