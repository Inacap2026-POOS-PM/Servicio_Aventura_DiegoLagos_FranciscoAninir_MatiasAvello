from infraestructura.repositorio_base import RepositorioBase


class RepositorioClientes(RepositorioBase):
    def __init__(self):
        super().__init__("cliente", "id_cliente")

    def buscar_por_rut_idx(self, con, indice):
        return con.execute("SELECT * FROM cliente WHERE rut_idx = ?", (indice,)).fetchone()