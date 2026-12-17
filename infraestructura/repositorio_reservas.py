from dominio.errores import Conflicto
from infraestructura.repositorio_base import RepositorioBase


class RepositorioReservas:
    reservas = RepositorioBase("reserva", "id_reserva")
    pagos = RepositorioBase("pago", "id_pago")
    operaciones = RepositorioBase("operacion_sincronizada", "id_evento")

    @staticmethod
    def salida(con, identificador):
        return con.execute("""
            SELECT s.*, p.activo AS paquete_activo,
                   EXISTS (
                       SELECT 1 FROM paquete_destino pd
                       WHERE pd.id_paquete = p.id_paquete
                   ) AND NOT EXISTS (
                       SELECT 1 FROM paquete_destino pd
                       LEFT JOIN destino d ON d.id_destino = pd.id_destino
                       WHERE pd.id_paquete = p.id_paquete
                         AND (d.disponible IS NULL OR d.disponible <> 1)
                   ) AS recorrido_disponible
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
            SELECT r.*, p.monto_clp, p.medio, e.datos_json AS evento_original
            FROM reserva AS r LEFT JOIN pago AS p ON p.id_reserva = r.id_reserva
            LEFT JOIN operacion_sincronizada e ON e.id_evento=r.codigo
                AND e.tipo='reserva_confirmada'
            WHERE r.codigo = ?
        """, (codigo,)).fetchone()

    @staticmethod
    def comprobante(con, codigo):
        """Datos del comprobante interno (RF29): sin RUT, contacto ni costos internos."""
        fila = con.execute("""
            SELECT r.id_reserva, r.codigo, datetime(r.fecha, 'localtime') AS fecha, r.estado,
                   r.cantidad_inicial, r.precio_unit_clp,
                   c.nombre_cif, c.apellido_cif, s.inicio, s.termino, s.lugar,
                   t.id_paquete, t.nombre AS paquete, p.monto_clp, p.medio
            FROM reserva r JOIN cliente c USING(id_cliente) JOIN salida s USING(id_salida)
            JOIN paquete t USING(id_paquete) JOIN pago p USING(id_reserva)
            WHERE r.codigo = ?
        """, (codigo,)).fetchone()
        if fila is None:
            return None
        destinos = [d["nombre"] for d in con.execute("""
            SELECT d.nombre FROM paquete_destino pd JOIN destino d USING(id_destino)
            WHERE pd.id_paquete = ? ORDER BY pd.orden_visita
        """, (fila["id_paquete"],))]
        cancelaciones = con.execute("""
            SELECT datetime(a.fecha, 'localtime') AS fecha, a.tipo, a.cantidad, v.monto_clp,
                   datetime(v.fecha, 'localtime') AS fecha_devolucion
            FROM cancelacion a LEFT JOIN devolucion v USING(id_cancelacion)
            WHERE a.id_reserva = ? AND a.estado = 'aprobada' ORDER BY a.fecha, a.id_cancelacion
        """, (fila["id_reserva"],)).fetchall()
        return fila, destinos, cancelaciones

    @staticmethod
    def historial(con, codigo, indice, vendedor, paquete):
        return con.execute("""
            SELECT r.codigo, r.fecha, r.estado, r.observaciones_cif, r.id_vendedor, u.nombre_usuario AS vendedor,
                   s.id_salida, s.inicio, s.termino, t.nombre AS paquete, t.id_paquete,
                   r.cantidad_inicial, r.precio_unit_clp, p.monto_clp, p.medio,
                   coalesce(sum(CASE WHEN a.estado='aprobada' THEN a.cantidad ELSE 0 END),0) AS devueltos,
                   max(CASE WHEN a.estado='pendiente' THEN 1 ELSE 0 END) AS pendiente
            FROM reserva r JOIN cliente c USING(id_cliente)
            JOIN usuario u ON u.id_usuario=r.id_vendedor
            JOIN salida s USING(id_salida) JOIN paquete t USING(id_paquete)
            JOIN pago p USING(id_reserva) LEFT JOIN cancelacion a USING(id_reserva)
            WHERE (r.codigo=:codigo OR c.rut_idx=:indice)
              AND (:vendedor IS NULL OR r.id_vendedor=:vendedor)
              AND (:paquete IS NULL OR t.id_paquete=:paquete)
            GROUP BY r.id_reserva ORDER BY r.fecha DESC,r.id_reserva DESC
        """, {"codigo":codigo, "indice":indice, "vendedor":vendedor, "paquete":paquete}).fetchall()
