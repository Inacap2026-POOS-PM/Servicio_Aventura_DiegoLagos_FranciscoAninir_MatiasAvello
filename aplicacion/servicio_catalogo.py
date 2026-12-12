
"""Servicios de administración del catálogo turístico."""

from dominio.destino import Destino
from dominio.errores import (
    AccesoDenegado,
    Conflicto,
    DatosInvalidos,
)
from dominio.pago import validar_entero_positivo
from dominio.usuario import Rol

from infraestructura.repositorio_catalogo import (
    RepositorioCatalogo,
)


ROLES_CATALOGO = frozenset({
    Rol.ADMINISTRADOR,
    Rol.SUPERADMINISTRADOR,
})


class ServicioCatalogo:
    """Coordina las operaciones autorizadas del catálogo."""

    def __init__(self, acceso):
        self.acceso = acceso
        self.base = acceso.base
        self.repo = RepositorioCatalogo()

    def _autorizar(self, con):
        """Comprueba la sesión y los permisos actuales."""

        usuario = self.acceso.exigir_sesion(con)

        if (
            not usuario.activo
            or usuario.rol not in ROLES_CATALOGO
        ):
            raise AccesoDenegado(
                "Tu cuenta no tiene permiso "
                "para gestionar el catálogo."
            )

    @staticmethod
    def _validar_destino(destino):
        if not isinstance(destino, Destino):
            raise DatosInvalidos(
                "Completa los datos del destino."
            )

        return destino.normalizado()

    @staticmethod
    def _datos_persistencia(destino):
        """Convierte la entidad a los campos de la tabla."""

        return {
            "nombre": destino.nombre,
            "descripcion": destino.descripcion,
            "ubicacion": destino.ubicacion,
            "disponible": int(destino.disponible),
            "entrada_clp": destino.entrada_clp,
        }

    @staticmethod
    def _desde_fila(fila):
        """Reconstruye una entidad a partir de SQLite."""

        return Destino(
            nombre=fila["nombre"],
            descripcion=fila["descripcion"],
            ubicacion=fila["ubicacion"],
            entrada_clp=fila["entrada_clp"],
            disponible=bool(fila["disponible"]),
            id_destino=fila["id_destino"],
        )

    def _obtener(self, con, identificador):
        """Comprueba que el destino exista."""

        validar_entero_positivo(identificador)

        fila = self.repo.destinos.obtener(
            con,
            identificador,
        )

        if fila is None:
            raise DatosInvalidos(
                "El destino seleccionado no está disponible "
                "en el catálogo."
            )

        return self._desde_fila(fila)

    def registrar_destino(self, destino: Destino) -> int:
        """Registra un destino mediante una transacción."""

        with self.base.transaccion() as con:

            self._autorizar(con)

            destino = self._validar_destino(destino)

            if destino.id_destino is not None:
                raise DatosInvalidos(
                    "Un destino nuevo no debe tener "
                    "un identificador asignado."
                )

            return self.repo.destinos.insertar(
                con,
                self._datos_persistencia(destino),
            )

    def obtener_destino(self, identificador: int) -> Destino:
        """Consulta un destino existente."""

        with self.base.transaccion(
            escritura=False
        ) as con:

            self._autorizar(con)

            return self._obtener(
                con,
                identificador,
            )

    def modificar_destino(
        self,
        identificador: int,
        destino: Destino,
    ) -> None:
        """Modifica los datos de un destino existente."""

        with self.base.transaccion() as con:

            self._autorizar(con)

            self._obtener(
                con,
                identificador,
            )

            destino = self._validar_destino(destino)

            if destino.id_destino not in (
                None,
                identificador,
            ):
                raise DatosInvalidos(
                    "El identificador del destino "
                    "no corresponde al registro seleccionado."
                )

            self.repo.actualizar_destino(
                con,
                identificador,
                self._datos_persistencia(destino),
            )

    def listar_destinos(
        self,
        solo_disponibles=True,
    ) -> list[Destino]:
        """Lista destinos disponibles o todo el catálogo."""

        with self.base.transaccion(
            escritura=False
        ) as con:

            self._autorizar(con)

            if type(solo_disponibles) is not bool:
                raise DatosInvalidos(
                    "Selecciona un listado válido."
                )

            filas = self.repo.listar_destinos(
                con,
                solo_disponibles,
            )

            return [
                self._desde_fila(fila)
                for fila in filas
            ]

    def retirar_destino(
        self,
        identificador: int,
    ) -> None:
        """Retira un destino conservando sus relaciones."""

        with self.base.transaccion() as con:

            self._autorizar(con)

            self._obtener(
                con,
                identificador,
            )

            self.repo.retirar_destino(
                con,
                identificador,
            )

    def eliminar_destino(
        self,
        identificador: int,
    ) -> None:
        """Elimina únicamente destinos locales sin referencias."""

        with self.base.transaccion() as con:

            self._autorizar(con)

            self._obtener(
                con,
                identificador,
            )

            if self.repo.destino_utilizado(
                con,
                identificador,
            ):
                raise Conflicto(
                    "El destino pertenece a un paquete. "
                    "Solo puedes retirarlo del catálogo."
                )

            if self.repo.tiene_vinculo_remoto(con):
                raise Conflicto(
                    "La instalación está sincronizada. "
                    "Retira el destino para conservar "
                    "la consistencia de los datos."
                )

            self.repo.eliminar_destino(
                con,
                identificador,
            )
