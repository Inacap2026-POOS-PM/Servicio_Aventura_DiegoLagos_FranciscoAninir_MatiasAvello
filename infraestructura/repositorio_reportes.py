"""Una fila por salida. Las devoluciones se agrupan antes de sumar los pagos."""


class RepositorioReportes:
    @staticmethod
    def por_periodo(con, desde, hasta):
        return con.execute("""
            WITH ajustes AS (
                SELECT c.id_reserva, SUM(c.cantidad) AS liberados, SUM(d.monto_clp) AS reintegro
                FROM cancelacion c JOIN devolucion d USING(id_cancelacion)
                WHERE c.estado='aprobada' GROUP BY c.id_reserva
            ), ventas AS (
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