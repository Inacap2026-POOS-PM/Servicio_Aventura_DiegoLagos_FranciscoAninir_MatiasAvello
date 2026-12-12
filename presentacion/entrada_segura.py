
import os
import sys
import warnings
from getpass import getpass, GetPassWarning

from dominio.errores import Configuracion


def _leer_getpass(mensaje, **opciones):
    """Impide que getpass recurra a una lectura visible."""
    with warnings.catch_warnings():
        warnings.simplefilter("error", GetPassWarning)
        try:
            return getpass(mensaje, **opciones)
        except GetPassWarning:
            raise Configuracion(
                "No se puede ocultar la contraseña."
            ) from None


def _leer_windows(mensaje):
    """Lee caracteres en Windows sin mostrar la contraseña."""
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
                continue
            if tecla in ("\x00", "\xe0"):
                msvcrt.getwch()
                continue
            if tecla.isprintable():
                caracteres.append(tecla)
                print("*", end="", flush=True)
    finally:
        print()


def leer_contrasena(mensaje="Contraseña: "):
    """Lee una contraseña únicamente en una terminal interactiva."""
    if not sys.stdin.isatty():
        raise Configuracion("Utiliza una terminal interactiva.")
    if sys.version_info >= (3, 14):
        return _leer_getpass(mensaje, echo_char="*")
    if os.name != "nt":
        return _leer_getpass(mensaje)
    return _leer_windows(mensaje)
