"""Una fila por salida. Las devoluciones se agrupan antes de sumar los pagos."""


AJUSTES = """
    ajustes AS (
        SELECT c.id_reserva, SUM(c.cantidad) AS liberados, SUM(d.monto_clp) AS reintegro
        FROM cancelacion c JOIN devolucion d USING(id_cancelacion)
        WHERE c.estado='aprobada' GROUP BY c.id_reserva
    )"""


class RepositorioReportes:
    @staticmethod
    def por_periodo(con, desde, hasta):
        return con.execute("""
            WITH""" + AJUSTES + """, ventas AS (
                SELECT r.id_salida, SUM(r.cantidad_inicial) AS vendidos,
                       SUM(p.monto_clp) AS pagos, SUM(a.liberados) AS devueltos,
                       SUM(a.reintegro) AS devoluciones
                FROM reserva r JOIN pago p USING(id_reserva)
                LEFT JOIN ajustes a USING(id_reserva)
                GROUP BY r.id_salida
            )
            SELECT s.id_salida, t.nombre, s.inicio, s.cupo_maximo,
                   s.gasto_fijo_clp, s.gasto_var_clp, s.entradas_clp,
                   COALESCE(v.vendidos,0) AS vendidos, COALESCE(v.pagos,0) AS pagos,
                   COALESCE(v.devueltos,0) AS devueltos, COALESCE(v.devoluciones,0) AS devoluciones
            FROM salida s JOIN paquete t USING(id_paquete)
            LEFT JOIN ventas v USING(id_salida)
            WHERE s.inicio BETWEEN ? AND ? ORDER BY s.inicio,s.id_salida
        """, (desde, hasta)).fetchall()

    @staticmethod
    def ventas_por_compra(con, desde, hasta, vendedor=None):
        """Una fila por reserva según su fecha de compra en la hora local del equipo."""
        return con.execute("""
            WITH""" + AJUSTES + """
            SELECT r.codigo, datetime(r.fecha, 'localtime') AS fecha, r.id_vendedor,
                   u.nombre_usuario AS vendedor, t.nombre AS paquete, s.inicio,
                   r.cantidad_inicial AS vendidos, COALESCE(a.liberados, 0) AS devueltos,
                   p.monto_clp AS pagos, COALESCE(a.reintegro, 0) AS devoluciones
            FROM reserva r JOIN pago p USING(id_reserva) JOIN usuario u ON u.id_usuario = r.id_vendedor
            JOIN salida s USING(id_salida) JOIN paquete t USING(id_paquete)
            LEFT JOIN ajustes a USING(id_reserva)
            WHERE date(r.fecha, 'localtime') BETWEEN :desde AND :hasta
              AND (:vendedor IS NULL OR r.id_vendedor = :vendedor)
            ORDER BY r.fecha, r.id_reserva
        """, {"desde": desde, "hasta": hasta, "vendedor": vendedor}).fetchall()
