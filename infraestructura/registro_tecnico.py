
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from dominio.errores import Configuracion


def configurar_registros(carpeta):
    """Configura los registros técnicos locales del sistema."""

    ruta = Path(carpeta) / "logs"

    logger = logging.getLogger("infraestructura")
    logger.setLevel(logging.WARNING)
    logger.propagate = False

    if any(
        handler.get_name() == "registro_aventura"
        for handler in logger.handlers
    ):
        return

    try:
        ruta.mkdir(parents=True, exist_ok=True)

        manejador = RotatingFileHandler(
            ruta / "servicio_aventura.log",
            maxBytes=1_048_576,
            backupCount=3,
            encoding="utf-8",
        )

    except OSError:
        raise Configuracion(
            "No se pudo preparar el registro técnico."
        ) from None

    manejador.set_name("registro_aventura")
    manejador.setLevel(logging.WARNING)

    formato = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    manejador.setFormatter(formato)
    logger.addHandler(manejador)
