from infraestructura.repositorio_base import RepositorioBase


class RepositorioReservas:
    reservas = RepositorioBase("reserva", "id_reserva")
    pagos = RepositorioBase("pago", "id_pago")
    operaciones = RepositorioBase("operacion_sincronizada", "id_evento")