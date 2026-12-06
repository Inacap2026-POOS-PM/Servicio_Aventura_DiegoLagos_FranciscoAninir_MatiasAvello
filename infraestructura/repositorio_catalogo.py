from infraestructura.repositorio_base import RepositorioBase


class RepositorioCatalogo:
    destinos = RepositorioBase("destino", "id_destino")
    guias = RepositorioBase("guia", "id_guia")
    paquetes = RepositorioBase("paquete", "id_paquete")
    recorrido = RepositorioBase("paquete_destino", "id_paquete", "id_destino")
    salidas = RepositorioBase("salida", "id_salida")