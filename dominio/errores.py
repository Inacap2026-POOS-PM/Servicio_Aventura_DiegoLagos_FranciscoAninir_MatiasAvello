class ErrorAgencia(Exception):
    """Excepción base del sistema de reservas."""


class DatosInvalidos(ErrorAgencia):
    """Error de validación de datos."""


class AccesoDenegado(ErrorAgencia):
    """Error de autenticación o autorización."""


class Conflicto(ErrorAgencia):
    """Conflicto con los registros existentes."""


class Almacenamiento(ErrorAgencia):
    """Error de almacenamiento en la base de datos."""


class Configuracion(ErrorAgencia):
    """Error en la configuración del sistema."""


class ErrorHTTP(ErrorAgencia):
    """Error durante la comunicación HTTP."""

    def __init__(self, mensaje: str, codigo: int | None = None,
                 temporal: bool = False, resultado_incierto: bool = False,
                 espera_segundos: float | None = None) -> None:
        super().__init__(mensaje)
        self.codigo = codigo
        self.temporal = temporal
        self.resultado_incierto = resultado_incierto
        self.espera_segundos = espera_segundos