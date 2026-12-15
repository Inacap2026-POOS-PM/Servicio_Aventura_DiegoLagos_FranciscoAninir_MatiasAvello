"""Rendimiento de las salidas según su fecha de inicio, inclusive."""
from datetime import date

from dominio.errores import AccesoDenegado, DatosInvalidos
from dominio.usuario import Rol
from infraestructura.repositorio_reportes import RepositorioReportes


class ServicioReportes:
    def __init__(self, acceso):
        self.acceso = acceso
        self.repo = RepositorioReportes()

    def por_periodo(self, desde, hasta):
        with self.acceso.base.transaccion(False) as con:
            usuario = self.acceso.exigir_sesion(con)
            if usuario.rol not in (Rol.ADMINISTRADOR, Rol.SUPERADMINISTRADOR):
                raise AccesoDenegado("No tienes permiso para ver los reportes.")
            if type(desde) is not date or type(hasta) is not date or desde > hasta:
                raise DatosInvalidos("Revisa las fechas del período.")
            filas = self.repo.por_periodo(con, desde.isoformat(), hasta.isoformat())
        resultados = []
        for fila in filas:
            activos = fila["vendidos"] - fila["devueltos"]
            neto = fila["pagos"] - fila["devoluciones"]
            costo = fila["gasto_fijo_clp"] + activos * (fila["entradas_clp"] + fila["gasto_var_clp"])
            resultados.append(dict(fila, activos=activos, neto=neto, resultado=neto-costo,
                                   ocupacion=round(100 * activos / fila["cupo_maximo"], 2)))
        return resultados