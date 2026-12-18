import json
from uuid import uuid4

from infraestructura.repositorio_base import RepositorioBase


class RepositorioCancelaciones:
    cancelaciones = RepositorioBase("cancelacion", "id_cancelacion")
    devoluciones = RepositorioBase("devolucion", "id_devolucion")

    @staticmethod
    def detalle(con, codigo):
        return con.execute("""
            SELECT r.*, p.id_pago, p.medio, p.monto_clp, s.inicio,
                r.cantidad_inicial - coalesce(sum(CASE WHEN c.estado='aprobada'
                THEN c.cantidad ELSE 0 END),0) AS activos,
                max(CASE WHEN c.estado='pendiente' THEN c.id_cancelacion END) AS pendiente
            FROM reserva r JOIN pago p USING(id_reserva) JOIN salida s USING(id_salida)
            LEFT JOIN cancelacion c USING(id_reserva)
            WHERE r.codigo=? GROUP BY r.id_reserva
        """, (codigo,)).fetchone()

    @staticmethod
    def pendientes(con):
        return con.execute("""
            SELECT c.id_cancelacion, r.codigo, c.cantidad, c.motivo_cif, c.fecha, s.inicio
            FROM cancelacion c JOIN reserva r USING(id_reserva) JOIN salida s USING(id_salida)
            WHERE c.estado='pendiente' ORDER BY c.id_cancelacion
        """).fetchall()

    @staticmethod
    def resolver(con, identificador, estado, usuario):
        return con.execute("""
            UPDATE cancelacion SET estado=?, resuelto_por=?
            WHERE id_cancelacion=? AND estado='pendiente'
        """, (estado, usuario, identificador)).rowcount

    @staticmethod
    def marcar_cancelada(con, identificador):
        con.execute("UPDATE reserva SET estado='cancelada' WHERE id_reserva=?", (identificador,))

    @staticmethod
    def corregir(con, identificador, vendedor, texto):
        con.execute("UPDATE reserva SET observaciones_cif=? WHERE id_reserva=?", (texto, identificador))
        # Registro de la corrección en el historial local de operaciones.
        datos = {"id_reserva": identificador, "id_vendedor": vendedor, "observaciones_cif": texto}
        con.execute("""
            INSERT INTO operacion_sincronizada(id_evento,tipo,datos_json)
            VALUES (?, 'observacion_corregida', ?)
        """, (str(uuid4()), json.dumps(datos)))
