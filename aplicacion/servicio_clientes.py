from dominio.cliente import Cliente, normalizar_correo_cliente, normalizar_rut
from dominio.datos_contacto import normalizar_telefono
from dominio.errores import AccesoDenegado, Conflicto, DatosInvalidos
from dominio.usuario import Rol
from infraestructura.repositorio_clientes import RepositorioClientes


class ClienteYaRegistrado(Conflicto):
    """El RUT coincide con una ficha existente."""


class ServicioClientes:
    def __init__(self, acceso, seguridad):
        self.acceso = acceso
        self.base = acceso.base
        self.seguridad = seguridad
        self.repo = RepositorioClientes()

    def _autorizar(self, con):
        if self.acceso.exigir_sesion(con).rol is not Rol.VENDEDOR:
            raise AccesoDenegado("La cuenta no tiene permiso para gestionar clientes.")

    def registrar(self, cliente: Cliente) -> int:
        with self.base.transaccion() as con:
            self._autorizar(con)
            if not isinstance(cliente, Cliente):
                raise DatosInvalidos("Completa la ficha del cliente.")
            ficha = cliente.normalizado()
            indice_rut = self.seguridad.indice("rut", ficha.rut)
            if self.repo.buscar_por_rut_idx(con, indice_rut) is not None:
                raise ClienteYaRegistrado("El cliente ya está registrado.")

            return self.repo.insertar(con, {
                "nombre_cif": self.seguridad.cifrar(ficha.nombre),
                "apellido_cif": self.seguridad.cifrar(ficha.apellido),
                "rut_cif": self.seguridad.cifrar(ficha.rut),
                "rut_idx": indice_rut,
                "telefono_cif": self.seguridad.cifrar(ficha.telefono),
                "telefono_idx": self.seguridad.indice("telefono", ficha.telefono),
                "correo_cif": self.seguridad.cifrar(ficha.correo),
            })

    def buscar_por_rut(self, rut: str) -> Cliente | None:
        with self.base.transaccion(escritura=False) as con:
            self._autorizar(con)
            indice = self.seguridad.indice("rut", normalizar_rut(rut))
            fila = self.repo.buscar_por_rut_idx(con, indice)
            if fila is None:
                return None

            descifrar = self.seguridad.descifrar
            return Cliente(
                nombre=descifrar(fila["nombre_cif"]),
                apellido=descifrar(fila["apellido_cif"]),
                rut=descifrar(fila["rut_cif"]),
                telefono=descifrar(fila["telefono_cif"]),
                correo=descifrar(fila["correo_cif"]),
                id_cliente=fila["id_cliente"],
            )

    def actualizar_contacto(self, rut: str, telefono: str, correo: str) -> Cliente:
        """RF26: cambia solo teléfono y correo. El RUT y el nombre no se editan libremente (RN12)."""
        with self.base.transaccion() as con:
            self._autorizar(con)
            fila = self.repo.buscar_por_rut_idx(con, self.seguridad.indice("rut", normalizar_rut(rut)))
            if fila is None:
                raise DatosInvalidos("No se encontró la ficha. Revisa el RUT.")
            telefono = normalizar_telefono(telefono)
            correo = normalizar_correo_cliente(correo)
            self.repo.actualizar_contacto(con, fila["id_cliente"], self.seguridad.cifrar(telefono),
                                          self.seguridad.indice("telefono", telefono),
                                          self.seguridad.cifrar(correo))
        return self.buscar_por_rut(rut)
