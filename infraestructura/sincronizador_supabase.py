
"""Una instalación por proyecto: envío idempotente y confirmación remota."""

import json
import logging
import threading
import time
from datetime import datetime, timezone

from dominio.errores import (
    AccesoDenegado,
    Almacenamiento,
    Configuracion,
    Conflicto,
    DatosInvalidos,
    ErrorHTTP,
)
from dominio.pago import validar_entero_positivo
from infraestructura.repositorio_reservas import RepositorioReservas
from infraestructura.repositorio_sincronizacion import RepositorioSincronizacion

LOG = logging.getLogger(__name__)


class SincronizadorSupabase:
    def __init__(self, base, seguridad, remoto, reloj=time.time):
        self.base, self.seguridad, self.remoto = base, seguridad, remoto
        self.reloj = reloj
        self.repo = RepositorioSincronizacion(base)
        self.repo.inicializar()
        self._token = None
        self._vence = 0
        self._lock = threading.Lock()
        self._parar = threading.Event()
        self._hilo = None
        self._proximo = 0
        self._fallos = 0
        self._estado = ("sin_vincular", None)

    @property
    def estado(self):
        return self._estado[0]

    @property
    def estado_detallado(self):
        return self._estado

    def _actualizar_estado(self, estado, detalle=None):
        self._estado = (estado, detalle)

    def _guardar_tokens(self, datos):
        refresh = datos.get("refresh_token")
        token = datos.get("access_token")
        self.remoto._token(token)

        if not isinstance(refresh, str) or not refresh or len(refresh) > 4096:
            raise AccesoDenegado("Vuelve a vincular la sincronización.")

        duracion = datos.get("expires_in", 300)

        if type(duracion) is not int or not 1 <= duracion <= 86400:
            raise AccesoDenegado("Vuelve a vincular la sincronización.")

        with self.base.transaccion() as con:
            self.repo.guardar_credencial(
                con,
                self.remoto.url,
                self.seguridad.cifrar(refresh),
            )

        self._token, self._vence = token, self.reloj() + max(1, duracion - 60)

    def vincular(self, correo, clave):
        """Solo debe invocarse tras autorizar al superadministrador local."""

        with self._lock:
            with self.base.transaccion(False) as con:
                cfg = dict(self.repo.configuracion(con))

                if cfg["proyecto"] and cfg["proyecto"] != self.remoto.url:
                    raise Configuracion(
                        "Esta base ya pertenece a otro proyecto. "
                        "No cambies su configuración."
                    )

                if not cfg["vinculada"] and con.execute(
                    "SELECT 1 FROM reserva LIMIT 1"
                ).fetchone():
                    raise Configuracion(
                        "La base tiene ventas previas. "
                        "Necesita una migración antes de activar este modo."
                    )

            tokens = self.remoto.iniciar_sesion_remota(correo, clave)

            resultado = self.remoto.ejecutar_rpc(
                "av_vincular_equipo",
                tokens["access_token"],
                {"p_origen": cfg["origen"]},
            )

            if (
                not isinstance(resultado, dict)
                or resultado.get("vinculado") is not True
                or resultado.get("origen") != cfg["origen"]
            ):
                raise Configuracion("No se pudo vincular el proyecto.")

            self._guardar_tokens(tokens)
            self._proximo = self._fallos = 0
            self._actualizar_estado("listo")

    def _acceso_remoto(self, cfg):
        if cfg["proyecto"] != self.remoto.url:
            raise Configuracion(
                "La configuración no corresponde a esta instalación."
            )

        if self._token is None or self.reloj() >= self._vence:
            refresh = self.seguridad.descifrar(cfg["refresh_cif"])

            try:
                tokens = self.remoto.renovar_sesion(refresh)

            except ErrorHTTP as exc:
                if exc.codigo in {400, 401, 403}:
                    raise AccesoDenegado(
                        "Vuelve a vincular la sincronización."
                    ) from None

                raise

            self._guardar_tokens(tokens)

        return self._token

    @staticmethod
    def _json(texto):
        try:
            valor = json.loads(texto)

        except (json.JSONDecodeError, TypeError) as exc:
            raise DatosInvalidos(
                "No se pudo leer la operación pendiente."
            ) from exc

        if not isinstance(valor, dict):
            raise DatosInvalidos(
                "No se pudo leer la operación pendiente."
            )

        return valor

    def _aplicar(self, solicitud, respuesta):
        if (
            not isinstance(respuesta, dict)
            or respuesta.get("codigo") != solicitud["codigo"]
        ):
            raise DatosInvalidos(
                "No se pudo verificar el resultado de la operación."
            )

        estado = respuesta.get("estado")

        if estado not in {"confirmada", "requiere_revision"}:
            raise DatosInvalidos(
                "No se pudo verificar el resultado de la operación."
            )

        with self.base.transaccion() as con:
            pendiente = self.repo.solicitud(
                con,
                solicitud["codigo"],
            )

            if pendiente is None:
                raise Conflicto(
                    "No se pudo identificar la solicitud."
                )

            if pendiente["estado"] != "pendiente":
                return

            if estado == "confirmada":
                reserva = respuesta.get("reserva")
                pago = respuesta.get("pago")

                if (
                    not isinstance(reserva, dict)
                    or not isinstance(pago, dict)
                ):
                    raise DatosInvalidos(
                        "No se pudo verificar el resultado de la operación."
                    )

                reserva, pago = dict(reserva), dict(pago)

                esperados = {
                    "codigo": solicitud["codigo"],
                    "id_salida": solicitud["id_salida"],
                    "id_cliente": solicitud["id_cliente"],
                    "id_vendedor": solicitud["id_vendedor"],
                    "cantidad_inicial": solicitud["cantidad"],
                    "precio_unit_clp": solicitud["precio_unit_clp"],
                    "estado": "confirmada",
                    "observaciones_cif": solicitud["observaciones_cif"],
                    "movilizacion": solicitud["movilizacion"],
                }

                if any(
                    reserva.get(k) != v
                    for k, v in esperados.items()
                ):
                    raise Conflicto(
                        "No se pudo verificar el resultado de la operación."
                    )

                for valor in (
                    reserva.get("id_reserva"),
                    pago.get("id_pago"),
                ):
                    validar_entero_positivo(valor)

                if (
                    pago.get("id_reserva") != reserva["id_reserva"]
                    or pago.get("monto_clp") != solicitud["monto_clp"]
                    or pago.get("medio") != solicitud["medio"]
                ):
                    raise Conflicto(
                        "No se pudo verificar el resultado de la operación."
                    )

                for datos in (reserva, pago):
                    try:
                        fecha = datetime.fromisoformat(datos["fecha"])

                        if fecha.tzinfo is None:
                            raise ValueError("Fecha sin zona")

                        datos["fecha"] = fecha.astimezone(
                            timezone.utc
                        ).strftime("%Y-%m-%d %H:%M:%S")

                    except (KeyError, TypeError, ValueError) as exc:
                        raise DatosInvalidos(
                            "No se pudo verificar el resultado de la operación."
                        ) from exc

                RepositorioReservas.reservas.insertar(con, reserva)
                RepositorioReservas.pagos.insertar(con, pago)

            self.repo.finalizar(
                con,
                solicitud["codigo"],
                estado,
                self.seguridad.cifrar(json.dumps(respuesta)),
            )

    def sincronizar(self, forzar=False):
        # Nunca mantener una transacción SQLite abierta
        # durante una petición HTTP.

        if not self._lock.acquire(blocking=False):
            return False

        try:
            if (
                self.estado == "requiere_vinculacion"
                or (
                    not forzar
                    and self.reloj() < self._proximo
                )
            ):
                return False

            with self.base.transaccion(False) as con:
                cfg = dict(self.repo.configuracion(con))

                if not cfg["vinculada"]:
                    self._actualizar_estado("sin_vincular")
                    return False

                catalogo = self.repo.catalogo(con)

                pendientes = [
                    dict(fila)
                    for fila in self.repo.pendientes(
                        con,
                        int(self.reloj()) if not forzar else 2**62,
                    )
                ]

            token = self._acceso_remoto(cfg)

            ok = self.remoto.ejecutar_rpc(
                "av_sincronizar_catalogo",
                token,
                {
                    "p_origen": cfg["origen"],
                    "p_datos": catalogo,
                },
            )

            if (
                not isinstance(ok, dict)
                or ok.get("actualizado") is not True
            ):
                raise DatosInvalidos(
                    "No se pudo comprobar la sincronización."
                )

            for fila in pendientes:
                solicitud = self._json(
                    self.seguridad.descifrar(
                        fila["solicitud_cif"]
                    )
                )

                with self.base.transaccion() as con:
                    self.repo.aplazar(
                        con,
                        fila["codigo"],
                        int(self.reloj()) + 30,
                    )

                respuesta = self.remoto.ejecutar_rpc(
                    "av_confirmar_reserva",
                    token,
                    {
                        "p_origen": cfg["origen"],
                        "p_solicitud": solicitud,
                    },
                )

                self._aplicar(solicitud, respuesta)

            self._fallos = 0
            self._proximo = self.reloj() + 30
            self._actualizar_estado("al_dia")

            return True

        except ErrorHTTP as exc:
            if exc.codigo == 401:
                self._token = None

            if exc.codigo in {401, 403}:
                estado = "requiere_vinculacion"

            elif exc.temporal or exc.resultado_incierto:
                estado = "pendiente"

            else:
                estado = "revisar_configuracion"

            self._actualizar_estado(estado, str(exc))

            LOG.warning(
                "Sincronización no completada | HTTP: %s | Estado: %s",
                exc.codigo,
                estado,
            )

            self._fallos += 1

            demora = min(
                300,
                30 * 2 ** min(self._fallos - 1, 4),
            )

            self._proximo = self.reloj() + max(
                demora,
                exc.espera_segundos or 0,
            )

            return False

        except AccesoDenegado as exc:
            self._actualizar_estado(
                "requiere_vinculacion",
                str(exc),
            )

            LOG.warning(
                "Sincronización detenida por falta de autorización."
            )

            return False

        except (
            Almacenamiento,
            Configuracion,
            Conflicto,
            DatosInvalidos,
        ) as exc:

            self._actualizar_estado(
                "revisar_configuracion",
                str(exc),
            )

            LOG.warning(
                "Error de sincronización | Tipo: %s",
                type(exc).__name__,
            )

            self._proximo = self.reloj() + 300

            return False

        finally:
            self._lock.release()

    def iniciar(self):
        if self._hilo is not None and self._hilo.is_alive():
            return

        self._parar.clear()

        self._hilo = threading.Thread(
            target=self._trabajar,
            name="sincronizacion",
            daemon=True,
        )

        self._hilo.start()

    def _trabajar(self):
        while not self._parar.is_set():
            self.sincronizar()
            self._parar.wait(5)

    def detener(self):
        self._parar.set()

        if self._hilo is not None:
            self._hilo.join(timeout=1)
