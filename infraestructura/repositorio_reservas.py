from dominio.errores import Conflicto
from infraestructura.repositorio_base import RepositorioBase


class RepositorioReservas:
    reservas = RepositorioBase("reserva", "id_reserva")
    pagos = RepositorioBase("pago", "id_pago")
    operaciones = RepositorioBase("operacion_sincronizada", "id_evento")

    @staticmethod
    def salida(con, identificador):
        return con.execute("""
            SELECT s.*, p.activo AS paquete_activo
            FROM salida AS s JOIN paquete AS p ON p.id_paquete = s.id_paquete
            WHERE s.id_salida = ?
        """, (identificador,)).fetchone()

    @staticmethod
    def cliente_existe(con, identificador):
        return con.execute(
            "SELECT 1 FROM cliente WHERE id_cliente = ?", (identificador,)
        ).fetchone() is not None

    @staticmethod
    def cupos_vendidos(con, id_salida):
        # Un pago por reserva (UNIQUE). No duplicar las filas al sumar cancelaciones.
        filas = con.execute("""
            SELECT r.cantidad_inicial,
                   COALESCE((SELECT SUM(c.cantidad) FROM cancelacion AS c
                             WHERE c.id_reserva = r.id_reserva
                               AND c.estado = 'aprobada'), 0) AS devueltos
            FROM reserva AS r JOIN pago AS p ON p.id_reserva = r.id_reserva
            WHERE r.id_salida = ?
        """, (id_salida,)).fetchall()
        vendidos = 0
        for fila in filas:
            if not 0 <= fila["devueltos"] <= fila["cantidad_inicial"]:
                raise Conflicto("No se pudo comprobar la disponibilidad.")
            vendidos += fila["cantidad_inicial"] - fila["devueltos"]
        return vendidos

    @staticmethod
    def por_codigo(con, codigo):
        return con.execute("""
            SELECT r.*, p.monto_clp, p.medio
            FROM reserva AS r LEFT JOIN pago AS p ON p.id_reserva = r.id_reserva
            WHERE r.codigo = ?
        """, (codigo,)).fetchone()