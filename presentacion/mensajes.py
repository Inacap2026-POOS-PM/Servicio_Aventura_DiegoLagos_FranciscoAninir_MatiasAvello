
"""Presentación centralizada de mensajes de error del sistema."""

from dominio.persona import Persona
from dominio.errores import (
    ErrorAgencia,
    DatosInvalidos,
    AccesoDenegado,
    Conflicto,
    Almacenamiento,
    Configuracion,
    ErrorHTTP,
)


MENSAJES_PREDETERMINADOS = {
    DatosInvalidos: (
        "Los datos ingresados no son válidos. "
        "Revisa la información."
    ),
    AccesoDenegado: (
        "No se pudo autorizar la operación."
    ),
    Conflicto: (
        "Se detectó un conflicto en la información."
    ),
    Almacenamiento: (
        "No se pudo leer o guardar la información."
    ),
    Configuracion: (
        "Existe un problema de configuración. "
        "Contacta al responsable del sistema."
    ),
    ErrorHTTP: (
        "No se pudo completar la comunicación "
        "con el servicio remoto."
    ),
}

MENSAJE_GENERAL = (
    "No se pudo completar la operación. "
    "Contacta al responsable del sistema."
)


def clp(valor: int) -> str:
    """Pesos enteros con separador de miles chileno, solo para presentación."""
    return f"${valor:,} CLP".replace(",", ".")


def mensaje_error(error: ErrorAgencia) -> str:
    """Obtiene un mensaje de dominio destinado al usuario."""

    if not isinstance(error, ErrorAgencia):
        return MENSAJE_GENERAL

    mensaje = str(error).strip()

    if mensaje:
        return mensaje

    for tipo, predeterminado in MENSAJES_PREDETERMINADOS.items():
        if isinstance(error, tipo):
            return predeterminado

    return MENSAJE_GENERAL


def mostrar_error(error: ErrorAgencia) -> None:
    """Muestra un mensaje de error en la consola."""

    print(f"\n[ERROR] {mensaje_error(error)}")


def etiqueta_persona(persona: Persona) -> str:
    """La etiqueta depende de la entidad. Los permisos se verifican por rol."""
    return {"usuario": "Usuario", "cliente": "Cliente", "guia": "Guía"}[persona.tipo()]
