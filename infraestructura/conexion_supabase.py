"""Transporte REST opcional de H14; no sustituye el acceso local H03."""
import logging
import math
import os
import re
import ssl
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

import httpx
from dotenv import load_dotenv

from dominio.errores import AccesoDenegado, Configuracion, DatosInvalidos, ErrorHTTP

LOG = logging.getLogger(__name__)
TEMPORALES = {408, 429, 500, 502, 503, 504}
EXITO = {200, 201, 204, 206}
MENSAJE = "No se pudo completar la operación. Inténtalo más tarde."
INCIERTO = "No se pudo confirmar el resultado. Verifica el registro antes de repetir la operación."
DENEGADO = "No se pudo autorizar la operación."

MENSAJES_HTTP = {
    400: "El servicio remoto rechazó la solicitud.",
    401: "No se pudo autenticar la conexión remota.",
    403: "No se pudo autorizar la operación.",
    404: "El recurso solicitado no está disponible.",
    408: "El servicio remoto excedió el tiempo de espera.",
    409: "Existe un conflicto con la información remota.",
    422: "El servicio remoto no pudo procesar la información.",
    429: "Se realizaron demasiadas solicitudes. Inténtalo más tarde.",
    500: "El servicio remoto presentó un problema interno.",
    502: "El servicio remoto recibió una respuesta incorrecta.",
    503: "El servicio remoto no está disponible temporalmente.",
    504: "El servicio remoto tardó demasiado en responder.",
}


def mensaje_http(codigo, resultado_incierto=False):
    """Devuelve un mensaje seguro según la respuesta HTTP."""

    mensaje = MENSAJES_HTTP.get(codigo, MENSAJE)

    if resultado_incierto:
        return f"{mensaje} {INCIERTO}"

    return mensaje


def fallo_certificado(error):
    actual = error
    vistos = set()
    while actual is not None and id(actual) not in vistos:
        if isinstance(actual, ssl.SSLCertVerificationError):
            return True
        vistos.add(id(actual))
        actual = actual.__cause__ or actual.__context__
    return False


MENSAJES_TRANSPORTE = {
    httpx.ConnectTimeout: (
        "Se agotó el tiempo para establecer la conexión."
    ),
    httpx.ReadTimeout: (
        "El servicio remoto tardó demasiado en responder."
    ),
    httpx.WriteTimeout: (
        "Se agotó el tiempo para enviar la información."
    ),
    httpx.PoolTimeout: (
        "No hay conexiones disponibles temporalmente."
    ),
    httpx.ConnectError: (
        "No se pudo establecer la conexión. "
        "Revisa tu conexión a internet."
    ),
    httpx.ReadError: (
        "Se interrumpió la recepción de información."
    ),
    httpx.WriteError: (
        "Se interrumpió el envío de información."
    ),
    httpx.CloseError: (
        "No se pudo cerrar correctamente la conexión."
    ),
    httpx.RemoteProtocolError: (
        "El servicio remoto presentó un error de comunicación."
    ),
    httpx.LocalProtocolError: (
        "No se pudo preparar correctamente la solicitud."
    ),
    httpx.TimeoutException: (
        "Se agotó el tiempo de espera de la operación."
    ),
    httpx.NetworkError: (
        "Se produjo un problema de conexión."
    ),
}


def mensaje_transporte(error, resultado_incierto=False):
    """Clasifica errores de transporte sin exponer datos sensibles."""

    if fallo_certificado(error):
        return (
            "No se pudo verificar el certificado de seguridad. "
            "Contacta al responsable del sistema."
        )

    mensaje = (
        "No se pudo completar la comunicación "
        "con el servicio remoto."
    )

    for tipo, descripcion in MENSAJES_TRANSPORTE.items():
        if isinstance(error, tipo):
            mensaje = descripcion
            break

    if resultado_incierto:
        return f"{mensaje} {INCIERTO}"

    return mensaje



class ConexionSupabase:
    def __init__(self, url, clave, ruta_ca=None, transporte=None, esperar=time.sleep):
        if not isinstance(url, str) or not re.fullmatch(r"https://[a-z0-9-]+\.supabase\.co/?", url):
            raise Configuracion("Revisa la configuración del servicio.")
        if not isinstance(clave, str) or not re.fullmatch(r"sb_publishable_[A-Za-z0-9_-]+", clave):
            raise Configuracion("Revisa la configuración del servicio.")
        self.url = url.rstrip("/")
        self._clave = clave
        self._transporte = transporte
        self._esperar = esperar
        self.timeout = httpx.Timeout(10.0, connect=5.0, pool=5.0)
        try:
            self._tls = ssl.create_default_context(cafile=ruta_ca or None)
        except (OSError, ValueError) as exc:
            raise Configuracion("No se pudo configurar la comunicación segura.") from exc

    @classmethod
    def desde_entorno(cls):
        raiz = Path(__file__).resolve().parents[1]
        load_dotenv(raiz / ".env", interpolate=False)
        ca = os.getenv("SUPABASE_SSLROOTCERT")
        return cls(os.getenv("SUPABASE_URL", ""), os.getenv("SUPABASE_PUBLISHABLE_KEY", ""), raiz / ca if ca else None)

    
    def iniciar_sesion_remota(self, correo, clave):
        """Autentica sin almacenar ni registrar la contraseña."""

        if (
            not isinstance(correo, str)
            or not isinstance(clave, str)
            or not correo
            or not clave
        ):
            raise AccesoDenegado(DENEGADO)

        with self._cliente() as cliente:
            try:
                respuesta = cliente.post(
                    self.url + "/auth/v1/token",
                    params={"grant_type": "password"},
                    headers={"apikey": self._clave},
                    json={"email": correo, "password": clave},
                )

            except (
                httpx.TimeoutException,
                httpx.NetworkError,
                httpx.RemoteProtocolError,
            ) as exc:

                LOG.warning(
                    "Fallo de autenticación remota | Tipo: %s",
                    type(exc).__name__,
                )

                raise ErrorHTTP(
                    mensaje_transporte(exc),
                    temporal=not fallo_certificado(exc),
                ) from None

            except httpx.TransportError as exc:

                LOG.warning(
                    "Error de autenticación remota | Tipo: %s",
                    type(exc).__name__,
                )

                raise ErrorHTTP(
                    mensaje_transporte(exc)
                ) from None

        codigo = respuesta.status_code

        if codigo != 200:

            LOG.warning(
                "Autenticación remota no completada | HTTP: %s",
                codigo,
            )

            if codigo in {400, 401, 403}:
                raise AccesoDenegado(DENEGADO)

            raise ErrorHTTP(
                mensaje_http(codigo),
                codigo=codigo,
                temporal=codigo in TEMPORALES,
                espera_segundos=self._espera_servidor(respuesta),
            )

        try:
            datos = respuesta.json()
        except ValueError:
            raise ErrorHTTP(
                "El servicio remoto devolvió una respuesta no válida."
            ) from None

        if (
            not isinstance(datos, dict)
            or not isinstance(datos.get("refresh_token"), str)
            or not datos["refresh_token"]
        ):
            raise ErrorHTTP(
                "No se pudo verificar la sesión remota."
            )

        self._token(datos.get("access_token"))

        return datos

    

    def comprobar_disponibilidad(self):
        """Sondeo de Auth sin credenciales personales ni cambios de sesión."""
        try:
            with self._cliente() as cliente:
                respuesta = cliente.get(
                    self.url + "/auth/v1/health",
                    headers={"apikey": self._clave}, timeout=3.0,
                )
        except httpx.RequestError as exc:
            return ("certificado" if fallo_certificado(exc) else "sin_conexion"), 0
        if respuesta.status_code == 200:
            try:
                datos = respuesta.json()
            except (ValueError, UnicodeError):
                return "no_verificado", 0
            if isinstance(datos, dict) and datos.get("name") and datos.get("version"):
                return "disponible", 0
        if respuesta.status_code in (401, 403):
            return "configuracion", 0
        return "no_verificado", self._espera_servidor(respuesta) or 0

    def _cliente(self):
        return httpx.Client(timeout=self.timeout, verify=self._tls,
                            follow_redirects=False, trust_env=False,
                            transport=self._transporte)

    @staticmethod
    def _nombre(nombre):
        if not isinstance(nombre, str) or not re.fullmatch(r"[a-z_][a-z0-9_]*", nombre):
            raise DatosInvalidos("No se pudo completar la solicitud.")
        return nombre

    @staticmethod
    def _token(token):
        if not isinstance(token, str) or not re.fullmatch(r"[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+", token):
            raise AccesoDenegado(DENEGADO)
        return token

    @staticmethod
    def _demora(respuesta, intento):
        demora = 2 ** (intento - 1)
        valor = respuesta.headers.get("Retry-After", "") if respuesta is not None else ""
        try:
            if valor.isascii() and valor.isdecimal():
                demora = max(demora, int(valor))
            elif valor:
                fecha = parsedate_to_datetime(valor)
                if fecha.tzinfo is None:
                    fecha = fecha.replace(tzinfo=timezone.utc)
                demora = max(demora, (fecha - datetime.now(timezone.utc)).total_seconds())
        except (ValueError, TypeError, OverflowError):
            return None
        return demora if demora <= 30 else None

    @staticmethod
    def _espera_servidor(respuesta):
        valor = respuesta.headers.get("Retry-After", "")
        if not valor:
            return None
        try:
            if valor.isascii() and valor.isdecimal():
                segundos = float(valor)
            else:
                fecha = parsedate_to_datetime(valor)
                if fecha.tzinfo is None:
                    fecha = fecha.replace(tzinfo=timezone.utc)
                segundos = (fecha - datetime.now(timezone.utc)).total_seconds()
        except (ValueError, TypeError, OverflowError):
            return None
        return max(0, segundos) if math.isfinite(segundos) else None

    def consultar(self, tabla, token, parametros=None, renovar_token=None):
        """renovar_token: función de sesión que devuelve un access token nuevo.

        Se llama como máximo una vez ante 401; la función debe guardar el
        refresh token rotado de forma segura. Los parámetros provienen del servicio.
        """
        return self._solicitar("GET", self._nombre(tabla), token,
                               parametros=parametros, renovar_token=renovar_token)

    def ejecutar_rpc(self, funcion, token, datos):
        # No se repiten escrituras hasta disponer de idempotencia en el servidor.
        return self._solicitar("POST", "rpc/" + self._nombre(funcion), token, datos=datos)

    
    def renovar_sesion(self, refresh_token):
        """Renueva la sesión remota sin repetir solicitudes automáticamente."""

        if (
            not isinstance(refresh_token, str)
            or not refresh_token
            or len(refresh_token) > 4096
        ):
            raise AccesoDenegado(DENEGADO)

        with self._cliente() as cliente:
            try:
                respuesta = cliente.post(
                    self.url + "/auth/v1/token",
                    params={"grant_type": "refresh_token"},
                    headers={"apikey": self._clave},
                    json={"refresh_token": refresh_token},
                )

            except (
                httpx.TimeoutException,
                httpx.NetworkError,
                httpx.RemoteProtocolError,
            ) as exc:

                LOG.warning(
                    "Fallo de renovación de sesión | Tipo: %s",
                    type(exc).__name__,
                )

                certificado_invalido = fallo_certificado(exc)

                raise ErrorHTTP(
                    mensaje_transporte(
                        exc,
                        not certificado_invalido,
                    ),
                    temporal=not certificado_invalido,
                    resultado_incierto=not certificado_invalido,
                ) from None

            except httpx.TransportError as exc:

                LOG.warning(
                    "Error de renovación de sesión | Tipo: %s",
                    type(exc).__name__,
                )

                raise ErrorHTTP(
                    mensaje_transporte(exc, True),
                    resultado_incierto=True,
                ) from None

        codigo = respuesta.status_code

        if codigo != 200:

            LOG.warning(
                "Renovación de sesión no completada | HTTP: %s",
                codigo,
            )

            incierto = codigo not in {
                400, 401, 403, 404, 409, 422, 429
            }

            raise ErrorHTTP(
                DENEGADO if codigo in {400, 401, 403}
                else mensaje_http(codigo, incierto),
                codigo=codigo,
                temporal=codigo in TEMPORALES,
                resultado_incierto=incierto,
                espera_segundos=self._espera_servidor(respuesta),
            )

        try:
            datos = respuesta.json()
        except ValueError:
            raise ErrorHTTP(
                INCIERTO,
                codigo=200,
                resultado_incierto=True,
            ) from None

        if (
            not isinstance(datos, dict)
            or not isinstance(datos.get("refresh_token"), str)
            or not datos["refresh_token"]
        ):
            raise ErrorHTTP(
                INCIERTO,
                codigo=200,
                resultado_incierto=True,
            )

        self._token(datos.get("access_token"))

        return datos

    

    def _enviar_peticion(self, cliente, metodo, ruta, opciones, intento, max_intentos):
        """Envía una petición; solo un fallo recuperable de lectura permite reintento."""
        lectura = metodo == "GET"
        try:
            return cliente.request(metodo, self.url + "/rest/v1/" + ruta, **opciones)
        except (httpx.TimeoutException, httpx.NetworkError, httpx.RemoteProtocolError) as exc:
            if fallo_certificado(exc):
                LOG.warning("Fallo de verificación del certificado TLS.")
                raise ErrorHTTP(mensaje_transporte(exc)) from None
            LOG.warning(
                "Fallo de transporte | Tipo: %s | Intento: %s",
                type(exc).__name__, intento,
            )
            if intento == max_intentos:
                raise ErrorHTTP(
                    mensaje_transporte(exc, not lectura),
                    temporal=True, resultado_incierto=not lectura,
                ) from None
            return None
        except httpx.TransportError as exc:
            LOG.warning("Error de transporte | Tipo: %s", type(exc).__name__)
            raise ErrorHTTP(
                mensaje_transporte(exc, not lectura), resultado_incierto=not lectura,
            ) from None

    @staticmethod
    def _leer_respuesta_exitosa(respuesta, lectura):
        if respuesta.status_code == 204 or not respuesta.content:
            return None
        try:
            return respuesta.json()
        except ValueError:
            raise ErrorHTTP(
                MENSAJE if lectura else INCIERTO,
                respuesta.status_code, resultado_incierto=not lectura,
            ) from None

    @staticmethod
    def _codigo_servidor(respuesta):
        """Extrae solo códigos permitidos; nunca registra el cuerpo remoto."""
        try:
            detalle = respuesta.json()
        except ValueError:
            return "RESPUESTA_INVALIDA"
        if not isinstance(detalle, dict):
            return "NO_DISPONIBLE"
        valor = detalle.get("code")
        if isinstance(valor, str) and re.fullmatch(
            r"(?:[A-Z0-9]{5}|PGRST\d{3})", valor, flags=re.ASCII,
        ):
            return valor
        return "NO_DISPONIBLE"

    @staticmethod
    def _registrar_respuesta_fallida(respuesta, ruta, intento):
        LOG.warning(
            "Solicitud no completada | Operación: %s | HTTP: %s | Código servidor: %s | Intento: %s",
            ruta, respuesta.status_code, ConexionSupabase._codigo_servidor(respuesta), intento,
        )

    def _validar_reintento_http(self, respuesta, lectura, intento, max_intentos):
        codigo = respuesta.status_code
        temporal = codigo in TEMPORALES
        if temporal and intento < max_intentos:
            return
        incierto = not lectura and codigo not in {400, 401, 403, 404, 409, 422, 429}
        raise ErrorHTTP(
            mensaje_http(codigo, incierto), codigo, temporal, incierto,
            self._espera_servidor(respuesta),
        )

    def _esperar_reintento(self, respuesta, intento):
        demora = self._demora(respuesta, intento)
        if demora is None:
            codigo = respuesta.status_code if respuesta is not None else None
            raise ErrorHTTP(MENSAJE, codigo, temporal=True)
        self._esperar(demora)

    def _solicitar(self, metodo, ruta, token, parametros=None, datos=None, renovar_token=None):
        token = self._token(token)
        lectura = metodo == "GET"
        max_intentos = 3 if lectura else 1
        renovado = False
        with self._cliente() as cliente:
            for intento in range(1, max_intentos + 1):
                opciones = {
                    "headers": {"apikey": self._clave, "Authorization": f"Bearer {token}",
                                "Accept": "application/json"},
                    "params": parametros,
                    "json": datos,
                }
                respuesta = self._enviar_peticion(
                    cliente, metodo, ruta, opciones, intento, max_intentos,
                )
                if respuesta is not None:
                    codigo = respuesta.status_code
                    if codigo in EXITO:
                        return self._leer_respuesta_exitosa(respuesta, lectura)
                    self._registrar_respuesta_fallida(respuesta, ruta, intento)
                    if (codigo == 401 and lectura and renovar_token is not None
                            and not renovado and intento < max_intentos):
                        renovado = True
                        token = self._token(renovar_token())
                        continue
                    self._validar_reintento_http(respuesta, lectura, intento, max_intentos)
                self._esperar_reintento(respuesta, intento)