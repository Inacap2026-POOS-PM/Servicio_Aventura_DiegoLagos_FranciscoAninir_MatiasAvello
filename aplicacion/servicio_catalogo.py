
"""Servicios de administración del catálogo turístico."""

import json
from dataclasses import replace
from datetime import date

from dominio.destino import Destino
from dominio.errores import (
    AccesoDenegado,
    Conflicto,
    DatosInvalidos,
)
from dominio.guia import Guia
from dominio.pago import validar_entero_positivo
from dominio.paquete import Paquete
from dominio.salida import Salida, SalidaCatalogo
from dominio.usuario import Rol

from infraestructura.repositorio_catalogo import (
    RepositorioCatalogo,
)
from infraestructura.repositorio_reservas import (
    RepositorioReservas,
)


ROLES_CATALOGO = frozenset({
    Rol.ADMINISTRADOR,
    Rol.SUPERADMINISTRADOR,
})


class ServicioCatalogo:
    """Coordina las operaciones autorizadas del catálogo."""

    def __init__(self, acceso, hoy=date.today):
        self.acceso = acceso
        self.hoy = hoy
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

    def crear_paquete(
        self,
        nombre: str,
        descripcion: str,
        ids_destinos: list[int],
    ) -> int:
        """Guarda el paquete y su recorrido: todo o nada."""

        with self.base.transaccion() as con:

            self._autorizar(con)

            paquete = Paquete(nombre, descripcion)

            for id_destino in ids_destinos:
                paquete = paquete.agregar_destino(
                    self._obtener(con, id_destino)
                )

            paquete = paquete.normalizado()

            id_paquete = self.repo.paquetes.insertar(
                con,
                {
                    "nombre": paquete.nombre,
                    "descripcion": paquete.descripcion,
                },
            )

            for orden, destino in enumerate(
                paquete.destinos,
                start=1,
            ):
                self.repo.recorrido.insertar(
                    con,
                    {
                        "id_paquete": id_paquete,
                        "id_destino": destino.id_destino,
                        "orden_visita": orden,
                    },
                )

            return id_paquete

    def _obtener_paquete(self, con, id_paquete):
        """Reconstruye un paquete con sus destinos en orden."""

        validar_entero_positivo(id_paquete)

        fila = self.repo.paquetes.obtener(con, id_paquete)

        if fila is None:
            raise DatosInvalidos(
                "El paquete seleccionado no existe."
            )

        return Paquete(
            nombre=fila["nombre"],
            descripcion=fila["descripcion"],
            destinos=tuple(
                self._desde_fila(destino)
                for destino in self.repo.destinos_de_paquete(
                    con,
                    id_paquete,
                )
            ),
            activo=bool(fila["activo"]),
            id_paquete=fila["id_paquete"],
        )

    def obtener_paquete(self, id_paquete: int) -> Paquete:
        """Consulta un paquete existente."""

        with self.base.transaccion(
            escritura=False
        ) as con:

            self._autorizar(con)

            return self._obtener_paquete(con, id_paquete)

    def _exigir_guia_libre(self, con, id_guia, inicio, termino):
        """Rechaza un guía ocupado o que no trabaja esos días (RN07)."""

        validar_entero_positivo(id_guia)

        fila = self.repo.guias.obtener(con, id_guia)

        if fila is None:
            raise DatosInvalidos(
                "El guía seleccionado no existe."
            )

        # La agenda no usa datos personales: no hace falta descifrarlos.
        guia = Guia(
            nombre="",
            telefono="",
            correo="",
            dias_habilitados=tuple(
                json.loads(fila["dias_habilitados"])
            ),
            id_guia=id_guia,
        )

        ocupaciones = [
            (
                date.fromisoformat(salida["inicio"]),
                date.fromisoformat(salida["termino"]),
            )
            for salida in self.repo.agenda_guia(con, id_guia)
        ]

        if not guia.esta_libre(inicio, termino, ocupaciones):
            raise Conflicto(
                "El guía no está disponible en esas fechas."
            )

    def programar_salida(
        self,
        id_paquete: int,
        id_guia: int,
        salida: Salida,
    ) -> int:
        """Calcula el precio y publica una salida del paquete."""

        # La transacción bloquea otras escrituras: nadie puede ocupar
        # al guía entre la revisión de su agenda y el guardado.
        with self.base.transaccion() as con:

            self._autorizar(con)

            if not isinstance(salida, Salida):
                raise DatosInvalidos(
                    "Completa los datos de la salida."
                )

            paquete = self._obtener_paquete(
                con,
                id_paquete,
            ).normalizado()

            if not paquete.activo:
                raise Conflicto(
                    "El paquete está retirado del catálogo."
                )

            salida = replace(
                salida,
                entradas_clp=paquete.calcular_entradas(),
            ).normalizado(self.hoy())

            self._exigir_guia_libre(
                con,
                id_guia,
                salida.inicio,
                salida.termino,
            )

            return self.repo.salidas.insertar(
                con,
                {
                    "id_paquete": id_paquete,
                    "id_guia": id_guia,
                    "inicio": salida.inicio.isoformat(),
                    "termino": salida.termino.isoformat(),
                    "lugar": salida.lugar,
                    "cupo_maximo": salida.cupo_maximo,
                    "estado": "publicada",
                    "entradas_clp": salida.entradas_clp,
                    "gasto_var_clp": salida.gasto_var_clp,
                    "gasto_fijo_clp": salida.gasto_fijo_clp,
                    "pax_previstos": salida.pax_previstos,
                    "margen_pct": float(salida.margen_pct),
                    "precio_clp": salida.calcular_precio(),
                },
            )

    def _leer_salidas(self, con):
        """Reúne cada salida con sus destinos y cupos vendidos."""

        return [
            SalidaCatalogo(
                id_salida=fila["id_salida"],
                paquete=fila["paquete"],
                destinos=tuple(
                    destino["nombre"]
                    for destino in self.repo.destinos_de_paquete(
                        con,
                        fila["id_paquete"],
                    )
                ),
                inicio=date.fromisoformat(fila["inicio"]),
                termino=date.fromisoformat(fila["termino"]),
                lugar=fila["lugar"],
                precio_clp=fila["precio_clp"],
                cupo_maximo=fila["cupo_maximo"],
                # La misma cuenta que se usa al confirmar una reserva.
                cupos_vendidos=RepositorioReservas.cupos_vendidos(
                    con,
                    fila["id_salida"],
                ),
                estado=fila["estado"],
                paquete_activo=bool(fila["paquete_activo"]),
            )
            for fila in self.repo.listar_salidas(con)
        ]

    def listar_salidas_vigentes(self) -> list[SalidaCatalogo]:
        """Muestra al vendedor solo lo que puede vender (RF16)."""

        with self.base.transaccion(
            escritura=False
        ) as con:

            usuario = self.acceso.exigir_sesion(con)

            if usuario.rol is not Rol.VENDEDOR:
                raise AccesoDenegado(
                    "Tu cuenta no tiene permiso para vender salidas."
                )

            hoy = self.hoy()

            return [
                salida
                for salida in self._leer_salidas(con)
                if salida.se_puede_vender(hoy)
            ]

    def historial_salidas(self) -> list[SalidaCatalogo]:
        """Muestra al administrador todas las salidas (RN06)."""

        with self.base.transaccion(
            escritura=False
        ) as con:

            self._autorizar(con)

            return self._leer_salidas(con)
