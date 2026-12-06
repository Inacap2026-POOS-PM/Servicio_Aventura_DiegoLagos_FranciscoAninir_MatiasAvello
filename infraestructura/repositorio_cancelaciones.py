from infraestructura.repositorio_base import RepositorioBase


class RepositorioCancelaciones:
    cancelaciones = RepositorioBase("cancelacion", "id_cancelacion")
    devoluciones = RepositorioBase("devolucion", "id_devolucion")