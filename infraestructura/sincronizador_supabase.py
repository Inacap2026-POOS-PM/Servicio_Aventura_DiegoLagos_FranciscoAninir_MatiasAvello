
"""Una instalación por proyecto: envío idempotente y confirmación remota."""

import hashlib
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

INTERVALO_SONDEO = 15
INTERVALO_CICLO = 30
INTERVALO_CATALOGO = 300

VOLVER_A_VINCULAR = "Vuelve a vincular la sincronización."
RESULTADO_INVALIDO = "No se pudo verificar el resultado de la operación."


class SincronizadorSupabase:

    def __init__(self, base, seguridad, remoto, reloj=time.time):
        self.base = base
        self.seguridad = seguridad
        self.remoto = remoto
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
        self._red = ("comprobando", None)
        self._enviando = False
        self._ultima_confirmacion = None
        self._reservas_pendientes = None
        self._catalogo_pendiente = None
        self._vinculada = None
        self._monitor = None
        self._pausa_sondeo = 0
        self._revision_cuentas = self._revision_enviada = object()
        self._revision_leida = None

        self._ultima_huella = None
        self._ultimo_envio_catalogo = None
        self._recuperacion_401 = None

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

        if (
            not isinstance(refresh, str)
            or not refresh
            or len(refresh) > 4096
        ):
            raise AccesoDenegado(VOLVER_A_VINCULAR)

        duracion = datos.get("expires_in", 300)

        if (
            type(duracion) is not int
            or not 1 <= duracion <= 86400
        ):
            raise AccesoDenegado(VOLVER_A_VINCULAR)

        with self.base.transaccion() as con:
            self.repo.guardar_credencial(
                con,
                self.remoto.url,
                self.seguridad.cifrar(refresh),
            )

        self._token = token

        self._vence = (
            self.reloj() + max(1, duracion - 60)
        )

    def vincular(self, correo, clave):
        """Solo debe invocarse tras autorizar al superadministrador local."""

        with self._lock:

            with self.base.transaccion(False) as con:

                cfg = dict(
                    self.repo.configuracion(con)
                )

                if (
                    cfg["proyecto"]
                    and cfg["proyecto"] != self.remoto.url
                ):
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

            tokens = self.remoto.iniciar_sesion_remota(
                correo,
                clave,
            )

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
                raise Configuracion(
                    "No se pudo vincular el proyecto."
                )

            self._guardar_tokens(tokens)

            self._proximo = 0
            self._fallos = 0
            self._ultima_huella = None
            self._ultimo_envio_catalogo = None
            self._recuperacion_401 = None

            self._red = ("comprobando", None)
            self._ultima_confirmacion = None
            self._catalogo_pendiente = None
            self._pausa_sondeo = 0
            self._actualizar_estado("listo")

    def _acceso_remoto(self, cfg):

        if cfg["proyecto"] != self.remoto.url:
            raise Configuracion(
                "La configuración no corresponde a esta instalación."
            )

        if (
            self._token is None
            or self.reloj() >= self._vence
        ):
            refresh = self.seguridad.descifrar(
                cfg["refresh_cif"]
            )

            try:
                tokens = self.remoto.renovar_sesion(
                    refresh
                )

            except ErrorHTTP as exc:

                if exc.codigo in {400, 401, 403}:
                    raise AccesoDenegado(
                        VOLVER_A_VINCULAR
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

    @staticmethod
    def _huella_catalogo(catalogo):
        """Identifica la instantánea local sin registrar sus datos."""

        try:
            contenido = json.dumps(
                catalogo,
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=True,
                allow_nan=False,
            )

        except (TypeError, ValueError) as exc:

            raise DatosInvalidos(
                "No se pudo preparar el catálogo para sincronizar."
            ) from exc

        return hashlib.sha256(
            contenido.encode("utf-8")
        ).digest()

    def _requiere_envio_catalogo(self, huella, forzar):
        """Determina si corresponde enviar nuevamente el catálogo."""

        ultimo = self._ultimo_envio_catalogo
        ahora = self.reloj()

        return (
            forzar
            or self.estado != "al_dia"
            or huella != self._ultima_huella
            or ultimo is None
            or ahora < ultimo
            or ahora - ultimo >= INTERVALO_CATALOGO
        )

    @staticmethod
    def _validar_respuesta(solicitud, respuesta):

        if (
            not isinstance(respuesta, dict)
            or respuesta.get("codigo") != solicitud["codigo"]
        ):
            raise DatosInvalidos(RESULTADO_INVALIDO)

        estado = respuesta.get("estado")

        if estado not in {
            "confirmada",
            "requiere_revision",
        }:
            raise DatosInvalidos(RESULTADO_INVALIDO)

        return estado

    @staticmethod
    def _normalizar_fecha(datos):

        try:
            fecha = datetime.fromisoformat(
                datos["fecha"]
            )

            if fecha.tzinfo is None:
                raise ValueError("Fecha sin zona")

            datos["fecha"] = fecha.astimezone(
                timezone.utc
            ).strftime("%Y-%m-%d %H:%M:%S")

        except (KeyError, TypeError, ValueError) as exc:

            raise DatosInvalidos(
                RESULTADO_INVALIDO
            ) from exc

    def _validar_confirmacion(self, solicitud, respuesta):

        reserva = respuesta.get("reserva")
        pago = respuesta.get("pago")

        if (
            not isinstance(reserva, dict)
            or not isinstance(pago, dict)
        ):
            raise DatosInvalidos(RESULTADO_INVALIDO)

        reserva = dict(reserva)
        pago = dict(pago)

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
            raise Conflicto(RESULTADO_INVALIDO)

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
            raise Conflicto(RESULTADO_INVALIDO)

        for datos in (reserva, pago):
            self._normalizar_fecha(datos)

        return reserva, pago

    def _aplicar(self, solicitud, respuesta):

        estado = self._validar_respuesta(
            solicitud,
            respuesta,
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

                reserva, pago = self._validar_confirmacion(
                    solicitud,
                    respuesta,
                )

                RepositorioReservas.reservas.insertar(
                    con,
                    reserva,
                )

                RepositorioReservas.pagos.insertar(
                    con,
                    pago,
                )

            self.repo.finalizar(
                con,
                solicitud["codigo"],
                estado,
                self.seguridad.cifrar(
                    json.dumps(respuesta)
                ),
            )

    def _leer_ciclo(self, forzar):
        """Obtiene la instantánea local antes de utilizar HTTP."""

        with self.base.transaccion(False) as con:

            cfg = dict(
                self.repo.configuracion(con)
            )

            self._vinculada = bool(cfg["vinculada"])
            if not cfg["vinculada"]:

                self._actualizar_estado(
                    "sin_vincular"
                )

                return None

            self._reservas_pendientes = self.repo.contar_pendientes(con)
            catalogo = self.repo.catalogo(con)

            limite = (
                2**62
                if forzar
                else int(self.reloj())
            )

            pendientes = [
                dict(fila)
                for fila in self.repo.pendientes(
                    con,
                    limite,
                )
            ]

        return cfg, catalogo, pendientes

    def _limpiar_recuperacion(self, operacion):

        if self._recuperacion_401 == operacion:
            self._recuperacion_401 = None

    def _enviar_catalogo(
        self,
        cfg,
        catalogo,
        huella,
        token,
    ):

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

        self._confirmar_envio()
        self._revision_enviada = self._revision_leida
        self._catalogo_pendiente = False
        self._ultima_huella = huella
        self._ultimo_envio_catalogo = self.reloj()

        self._limpiar_recuperacion(
            ("catalogo", None)
        )

    def _enviar_reserva(self, cfg, fila, token):

        solicitud = self._json(
            self.seguridad.descifrar(
                fila["solicitud_cif"]
            )
        )

        with self.base.transaccion() as con:

            self.repo.aplazar(
                con,
                fila["codigo"],
                int(self.reloj()) + INTERVALO_CICLO,
            )

        respuesta = self.remoto.ejecutar_rpc(
            "av_confirmar_reserva",
            token,
            {
                "p_origen": cfg["origen"],
                "p_solicitud": solicitud,
            },
        )

        self._aplicar(
            solicitud,
            respuesta,
        )

        self._confirmar_envio()
        self._limpiar_recuperacion(
            ("reserva", fila["codigo"])
        )

    def _programar_recuperacion_401(
        self,
        exc,
        operacion,
    ):

        self._recuperacion_401 = (
            operacion or ("sesion", None)
        )

        self._actualizar_estado(
            "pendiente",
            "La sesión remota necesita renovarse. "
            "Se intentará recuperar automáticamente.",
        )

        self._proximo = (
            self.reloj()
            + max(
                INTERVALO_CICLO,
                exc.espera_segundos or 0,
            )
        )

        LOG.warning(
            "HTTP 401: se programó una renovación de sesión."
        )

    def _manejar_error_http(self, exc, operacion=None):
        """Gestiona los errores HTTP y actualiza la sincronización."""

        if exc.espera_segundos:
            self._pausa_sondeo = max(self._pausa_sondeo, self.reloj() + exc.espera_segundos)
        if exc.codigo is None:
            self._red = ("sin_conexion", self.reloj())
        elif exc.codigo >= 400:
            self._red = ("no_verificado", self.reloj())

        if exc.codigo == 401:

            self._token = None
            self._vence = 0

            if self._recuperacion_401 is None:

                self._programar_recuperacion_401(
                    exc,
                    operacion,
                )

                return

        if exc.codigo in {401, 403}:

            estado = "requiere_vinculacion"

        elif exc.temporal or exc.resultado_incierto:

            estado = "pendiente"

        else:

            estado = "revisar_configuracion"

        self._actualizar_estado(
            estado,
            str(exc),
        )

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

        self._proximo = (
            self.reloj()
            + max(
                demora,
                exc.espera_segundos or 0,
            )
        )

    def _ejecutar_envios(
        self,
        cfg,
        catalogo,
        huella,
        pendientes,
        enviar_catalogo,
        token,
    ):

        operacion = None

        try:

            if enviar_catalogo:

                operacion = ("catalogo", None)

                self._enviar_catalogo(
                    cfg,
                    catalogo,
                    huella,
                    token,
                )

            for fila in pendientes:

                operacion = (
                    "reserva",
                    fila["codigo"],
                )

                self._enviar_reserva(
                    cfg,
                    fila,
                    token,
                )

        except ErrorHTTP as exc:

            self._manejar_error_http(
                exc,
                operacion,
            )

            return False

        self._fallos = 0

        self._proximo = (
            self.reloj() + INTERVALO_CICLO
        )

        if self._recuperacion_401 is None:
            self._actualizar_estado("al_dia")

        return True

    def _sincronizar_ciclo(self, forzar):

        if (
            self.estado == "requiere_vinculacion"
            or (
                not forzar
                and self.reloj() < self._proximo
            )
        ):
            return False

        # Capturar antes de abrir SQLite. Un cambio durante la petición
        # pertenece al ciclo siguiente, aunque el servidor acepte este envío.
        self._revision_leida = self._revision_cuentas
        instantanea = self._leer_ciclo(forzar)

        if instantanea is None:
            return False

        cfg, catalogo, pendientes = instantanea

        huella = self._huella_catalogo(
            catalogo
        )

        self._catalogo_pendiente = huella != self._ultima_huella
        enviar_catalogo = (
            self._requiere_envio_catalogo(
                huella,
                forzar,
            )
        )

        if not enviar_catalogo and not pendientes:

            # Una instantánea idéntica ya fue aceptada previamente.
            self._revision_enviada = self._revision_leida
            # No hubo comunicación remota.
            # Se conserva el último estado real.

            self._proximo = (
                self.reloj() + INTERVALO_CICLO
            )

            return True

        self._enviando = True
        token = self._acceso_remoto(cfg)

        return self._ejecutar_envios(
            cfg,
            catalogo,
            huella,
            pendientes,
            enviar_catalogo,
            token,
        )

    def sincronizar(self, forzar=False):
        """Ejecuta un ciclo sin solapar ciclos ni mantener SQLite abierto durante HTTP."""

        if not self._lock.acquire(blocking=False):
            return False

        try:

            return self._sincronizar_ciclo(
                forzar
            )

        except ErrorHTTP as exc:

            self._manejar_error_http(exc)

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

            self._enviando = False
            self._lock.release()

    def _confirmar_envio(self):
        self._ultima_confirmacion = self.reloj()
        self._red = ("disponible", self._ultima_confirmacion)

    def avisar_cambio_cuenta(self):
        """Aviso posterior al commit local. No toma el bloqueo de red."""
        self._revision_cuentas = object()

    def _revisar_indicador(self):
        """Solo en el hilo de fondo. El sondeo nunca fuerza una escritura."""
        if not self._vinculada:
            return
        try:
            with self.base.transaccion(False) as con:
                self._reservas_pendientes = self.repo.contar_pendientes(con)
        except Almacenamiento:
            self._reservas_pendientes = None
        if self.estado in ("requiere_vinculacion", "revisar_configuracion"):
            return
        anterior = self._red
        instante = anterior[1]
        if instante is not None and 0 <= self.reloj() - instante < INTERVALO_SONDEO:
            return
        if self._enviando or self._parar.is_set() or self.reloj() < self._pausa_sondeo:
            return
        resultado, espera = self.remoto.comprobar_disponibilidad()
        # Descartar una respuesta tardía. Nunca esperar a una venta o a un reintento.
        if self._lock.acquire(blocking=False):
            try:
                if anterior is self._red:
                    self._red = (resultado, self.reloj())
                    self._pausa_sondeo = max(self._pausa_sondeo, self.reloj() + espera)
            finally:
                self._lock.release()

    def resumen_conexion(self):
        """Lectura para la ventana, sin bloquear Tk ni consultar SQLite."""
        red, instante = self._red
        if instante is not None and not 0 <= self.reloj() - instante < 45:
            red = "no_verificado"
        estado = self.estado
        catalogo = self._catalogo_pendiente
        if self._revision_enviada is not self._revision_cuentas:
            catalogo = True
        if estado == "requiere_vinculacion":
            red = "configuracion"
        elif estado == "revisar_configuracion":
            red = "error"
        elif self._vinculada is False:
            red = "sin_vincular"
        elif self._enviando:
            red = "enviando"
        elif red == "disponible":
            if estado == "pendiente" or self._reservas_pendientes or catalogo:
                red = "pendiente"
            elif self._reservas_pendientes is None or catalogo is None or estado != "al_dia":
                red = "no_verificado"
        return red, self._ultima_confirmacion, self._reservas_pendientes, catalogo

    def iniciar(self, monitor=False):

        if (
            self._hilo is not None
            and self._hilo.is_alive()
        ):
            return

        self._parar.clear()

        self._hilo = threading.Thread(
            target=self._trabajar,
            name="sincronizacion",
            daemon=True,
        )

        self._hilo.start()
        if monitor and not (self._monitor and self._monitor.is_alive()):
            self._monitor = threading.Thread(
                target=self._vigilar, name="estado_supabase", daemon=True
            )
            self._monitor.start()

    def _vigilar(self):
        while not self._parar.wait(5):
            self._revisar_indicador()

    def _trabajar(self):

        while not self._parar.is_set():

            self.sincronizar()

            self._parar.wait(5)

    def detener(self):

        self._parar.set()

        if self._hilo is not None:

            self._hilo.join(timeout=1)
        if self._monitor is not None:
            self._monitor.join(timeout=1)