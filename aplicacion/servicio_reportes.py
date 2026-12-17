"""Rendimiento por fecha de inicio de la salida o por fecha de compra, inclusive."""
from datetime import date

from dominio.errores import AccesoDenegado, DatosInvalidos
from dominio.usuario import Rol
from infraestructura.repositorio_reportes import RepositorioReportes


ADMINISTRACION = (Rol.ADMINISTRADOR, Rol.SUPERADMINISTRADOR)


def _con_neto(fila):
    return dict(fila, activos=fila["vendidos"] - fila["devueltos"],
                neto=fila["pagos"] - fila["devoluciones"])


class ServicioReportes:
    def __init__(self, acceso):
        self.acceso = acceso
        self.repo = RepositorioReportes()

    @staticmethod
    def _revisar(usuario, roles, desde, hasta):
        if usuario.rol not in roles:
            raise AccesoDenegado("No tienes permiso para ver los reportes.")
        if type(desde) is not date or type(hasta) is not date or desde > hasta:
            raise DatosInvalidos("Revisa las fechas del período.")

    def por_periodo(self, desde, hasta):
        with self.acceso.base.transaccion(False) as con:
            self._revisar(self.acceso.exigir_sesion(con), ADMINISTRACION, desde, hasta)
            filas = self.repo.por_periodo(con, desde.isoformat(), hasta.isoformat())
        resultados = []
        for fila in filas:
            activos = fila["vendidos"] - fila["devueltos"]
            neto = fila["pagos"] - fila["devoluciones"]
            costo = fila["gasto_fijo_clp"] + activos * (fila["entradas_clp"] + fila["gasto_var_clp"])
            resultados.append(dict(fila, activos=activos, neto=neto, resultado=neto-costo,
                                   ocupacion=round(100 * activos / fila["cupo_maximo"], 2)))
        return resultados

    def por_vendedor(self, desde, hasta):
        """Actividad de vendedores por fecha de compra (RF24). Solo administración."""
        with self.acceso.base.transaccion(False) as con:
            self._revisar(self.acceso.exigir_sesion(con), ADMINISTRACION, desde, hasta)
            filas = self.repo.ventas_por_compra(con, desde.isoformat(), hasta.isoformat())
        resumen = {}
        for fila in map(_con_neto, filas):
            total = resumen.setdefault(fila["id_vendedor"], dict(
                id_vendedor=fila["id_vendedor"], vendedor=fila["vendedor"], reservas=0,
                vendidos=0, devueltos=0, activos=0, pagos=0, devoluciones=0, neto=0))
            total["reservas"] += 1
            for clave in ("vendidos", "devueltos", "activos", "pagos", "devoluciones", "neto"):
                total[clave] += fila[clave]
        return sorted(resumen.values(), key=lambda f: (-f["neto"], f["vendedor"]))

    def mis_ventas(self, desde, hasta):
        """Ventas propias por fecha de compra, sin costos ni datos de otros vendedores (RF24)."""
        with self.acceso.base.transaccion(False) as con:
            usuario = self.acceso.exigir_sesion(con)
            self._revisar(usuario, (Rol.VENDEDOR,), desde, hasta)
            filas = self.repo.ventas_por_compra(con, desde.isoformat(), hasta.isoformat(),
                                                usuario.id_usuario)
        return [_con_neto(f) for f in filas]
