
"""Servicios de administración del catálogo turístico."""

import json
from dataclasses import replace
from datetime import date

from dominio.destino import Destino
from dominio.errores import (
    AccesoDenegado,
    Configuracion,
    Conflicto,
    DatosInvalidos,
)
from dominio.guia import Guia, normalizar_dias_habilitados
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

    def __init__(self, acceso, hoy=date.today, *, seguridad=None):
        self.seguridad = seguridad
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

    def _proteccion(self):
        if self.seguridad is None:
            raise Configuracion("Falta configurar la protección de datos.")
        return self.seguridad

    def registrar_guia(self, guia: Guia, *, conexion=None) -> int:
        """Usa la misma transacción al generar todo el catálogo de ejemplo."""
        if conexion is None:
            with self.base.transaccion() as con:
                return self.registrar_guia(guia, conexion=con)
        self._autorizar(conexion)
        if not isinstance(guia, Guia) or guia.id_guia is not None:
            raise DatosInvalidos("Revisa la ficha del nuevo guía.")
        ficha = guia.normalizado()
        cifrar = self._proteccion().cifrar
        return self.repo.guias.insertar(conexion, {
            "nombre_cif": cifrar(ficha.nombre),
            "telefono_cif": cifrar(ficha.telefono),
            "correo_cif": cifrar(ficha.correo),
            "dias_habilitados": json.dumps(ficha.dias_habilitados, ensure_ascii=False),
        })

    @staticmethod
    def _dias_guia(fila):
        try:
            return normalizar_dias_habilitados(json.loads(fila["dias_habilitados"]))
        except (ValueError, TypeError, DatosInvalidos) as error:
            raise Conflicto("No se pudo comprobar la agenda del guía.") from error

    def listar_guias(self) -> list[Guia]:
        with self.base.transaccion(escritura=False) as con:
            self._autorizar(con)
            descifrar = self._proteccion().descifrar
            return [
                Guia(
                    nombre=descifrar(f["nombre_cif"]),
                    telefono=descifrar(f["telefono_cif"]),
                    correo=descifrar(f["correo_cif"]),
                    dias_habilitados=self._dias_guia(f),
                    id_guia=f["id_guia"],
                )
                for f in self.repo.listar_guias(con)
            ]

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

            paquete = self._armar_paquete(
                con,
                nombre,
                descripcion,
                ids_destinos,
            )

            id_paquete = self.repo.paquetes.insertar(
                con,
                {
                    "nombre": paquete.nombre,
                    "descripcion": paquete.descripcion,
                },
            )

            self._guardar_recorrido(con, id_paquete, paquete)

            return id_paquete

    def modificar_paquete(
        self,
        id_paquete: int,
        nombre: str,
        descripcion: str,
        ids_destinos: list[int],
    ) -> None:
        """Cambia los textos y, si no tiene salidas, el recorrido."""

        with self.base.transaccion() as con:

            self._autorizar(con)

            actual = self._obtener_paquete(con, id_paquete)

            mismos_destinos = list(ids_destinos) == [
                destino.id_destino for destino in actual.destinos
            ]

            if mismos_destinos:
                paquete = replace(
                    actual,
                    nombre=nombre,
                    descripcion=descripcion,
                ).normalizado()

            else:
                # Las ventas anteriores deben conservar su recorrido.
                if self.repo.paquete_con_salidas(con, id_paquete):
                    raise Conflicto(
                        "El paquete ya tiene salidas. Crea otro paquete "
                        "para ofrecer un recorrido distinto."
                    )

                paquete = self._armar_paquete(
                    con,
                    nombre,
                    descripcion,
                    ids_destinos,
                )

            self.repo.actualizar_paquete(
                con,
                id_paquete,
                paquete.nombre,
                paquete.descripcion,
            )

            if not mismos_destinos:
                self.repo.borrar_recorrido(con, id_paquete)
                self._guardar_recorrido(con, id_paquete, paquete)

    def retirar_paquete(self, id_paquete: int) -> None:
        """Deja de ofrecer un paquete y conserva sus ventas."""

        with self.base.transaccion() as con:

            self._autorizar(con)
            self._obtener_paquete(con, id_paquete)
            self.repo.retirar_paquete(con, id_paquete)

    def eliminar_paquete(self, id_paquete: int) -> None:
        """Elimina únicamente paquetes locales sin salidas (RF15)."""

        with self.base.transaccion() as con:

            self._autorizar(con)
            self._obtener_paquete(con, id_paquete)

            # Toda reserva pertenece a una salida: basta revisar salidas.
            if self.repo.paquete_con_salidas(con, id_paquete):
                raise Conflicto(
                    "El paquete tiene salidas registradas. "
                    "Solo puedes retirarlo del catálogo."
                )

            if self.repo.tiene_vinculo_remoto(con):
                raise Conflicto(
                    "La instalación está sincronizada. "
                    "Retira el paquete para conservar "
                    "la consistencia de los datos."
                )

            self.repo.borrar_recorrido(con, id_paquete)
            self.repo.eliminar_paquete(con, id_paquete)

    def _armar_paquete(self, con, nombre, descripcion, ids_destinos):
        """Reúne los destinos elegidos y valida el paquete."""

        paquete = Paquete(nombre, descripcion)

        for id_destino in ids_destinos:
            paquete = paquete.agregar_destino(
                self._obtener(con, id_destino)
            )

        paquete = paquete.normalizado()
        paquete.exigir_destinos_disponibles()

        return paquete

    def _guardar_recorrido(self, con, id_paquete, paquete):
        """Guarda los destinos en su orden de visita."""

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
            dias_habilitados=self._dias_guia(fila),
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

            return self._publicar(con, id_paquete, id_guia, salida)

    def reutilizar_salida(
        self,
        id_salida: int,
        inicio: date,
        termino: date,
        id_guia: int | None = None,
    ) -> int:
        """Publica otra vez un recorrido cambiando las fechas (RF18).

        Si no se indica otro guía, conserva el de la salida anterior.
        Los datos de la salida anterior y sus reservas no se tocan.
        """

        with self.base.transaccion() as con:

            self._autorizar(con)

            validar_entero_positivo(id_salida)

            fila = self.repo.salidas.obtener(con, id_salida)

            if fila is None:
                raise DatosInvalidos(
                    "La salida seleccionada no existe."
                )

            return self._publicar(
                con,
                fila["id_paquete"],
                fila["id_guia"] if id_guia is None else id_guia,
                Salida(
                    inicio=inicio,
                    termino=termino,
                    lugar=fila["lugar"],
                    cupo_maximo=fila["cupo_maximo"],
                    gasto_var_clp=fila["gasto_var_clp"],
                    gasto_fijo_clp=fila["gasto_fijo_clp"],
                    pax_previstos=fila["pax_previstos"],
                    margen_pct=fila["margen_pct"],
                ),
            )

    def _publicar(self, con, id_paquete, id_guia, salida):
        """Revisa paquete, guía, capacidad y precio antes de guardar."""

        paquete = self._obtener_paquete(con, id_paquete)

        if not paquete.activo:
            raise Conflicto(
                "El paquete está retirado del catálogo."
            )

        paquete.exigir_destinos_disponibles()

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
                    self._desde_fila(destino)
                    for destino in self.repo.destinos_de_paquete(
                        con,
                        fila["id_paquete"],
                    )
                ),
                inicio=date.fromisoformat(fila["inicio"]),
                termino=date.fromisoformat(fila["termino"]),
                lugar=fila["lugar"],
                precio_clp=fila["precio_clp"],
                entradas_clp=fila["entradas_clp"],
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

    def listar_salidas_vigentes(
        self,
        desde: date | None = None,
        hasta: date | None = None,
        cupos: int = 1,
        destino: str = "",
        precio_max: int | None = None,
    ) -> list[SalidaCatalogo]:
        """Muestra al vendedor solo lo que puede vender (RF16).

        Puede filtrar por fecha de inicio, cupos necesarios (RF17), un destino del recorrido
        y el precio máximo por persona.
        """

        validar_entero_positivo(cupos)
        if precio_max is not None:
            validar_entero_positivo(precio_max)
        texto = destino.strip().lower() if isinstance(destino, str) else ""

        if any(valor is not None and type(valor) is not date for valor in (desde, hasta)):
            raise DatosInvalidos("Revisa las fechas del período.")

        if desde is not None and hasta is not None and desde > hasta:
            raise DatosInvalidos(
                "La fecha inicial no puede ser posterior a la final."
            )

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
                and (desde is None or salida.inicio >= desde)
                and (hasta is None or salida.inicio <= hasta)
                and salida.cupos_disponibles() >= cupos
                and (not texto or any(texto in d.nombre.lower() for d in salida.destinos))
                and (precio_max is None or salida.precio_clp <= precio_max)
            ]

    def historial_salidas(self) -> list[SalidaCatalogo]:
        """Muestra al administrador todas las salidas (RN06)."""

        with self.base.transaccion(
            escritura=False
        ) as con:

            self._autorizar(con)

            return self._leer_salidas(con)

    def listar_paquetes(self) -> list[Paquete]:
        with self.base.transaccion(False) as con:
            self._autorizar(con)
            return [self._obtener_paquete(con, i) for i in self.repo.ids_paquetes(con)]

    def filtrar_salidas(self, desde: date, hasta: date, cupos: int) -> list[SalidaCatalogo]:
        """Filtro administrativo sin conceder permisos de venta."""
        validar_entero_positivo(cupos)
        if type(desde) is not date or type(hasta) is not date or desde > hasta:
            raise DatosInvalidos("Revisa las fechas del período.")
        hoy = self.hoy()
        return [s for s in self.historial_salidas() if s.se_puede_vender(hoy)
                and desde <= s.inicio <= hasta and s.cupos_disponibles() >= cupos]
