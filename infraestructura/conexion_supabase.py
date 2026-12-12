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


def fallo_certificado(error):
    actual = error
    vistos = set()
    while actual is not None and id(actual) not in vistos:
        if isinstance(actual, ssl.SSLCertVerificationError):
            return True
        vistos.add(id(actual))
        actual = actual.__cause__ or actual.__context__
    return False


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
        except (OSError, ssl.SSLError, ValueError) as exc:
            raise Configuracion("No se pudo configurar la comunicación segura.") from exc

    @classmethod
    def desde_entorno(cls):
        raiz = Path(__file__).resolve().parents[1]
        load_dotenv(raiz / ".env", interpolate=False)
        ca = os.getenv("SUPABASE_SSLROOTCERT")
        return cls(os.getenv("SUPABASE_URL", ""), os.getenv("SUPABASE_PUBLISHABLE_KEY", ""), raiz / ca if ca else None)

    def iniciar_sesion_remota(self, correo, clave):
        """Credencial introducida una vez; la contraseña no se guarda ni registra."""
        if not isinstance(correo, str) or not isinstance(clave, str) or not correo or not clave:
            raise AccesoDenegado(DENEGADO)
        with self._cliente() as cliente:
            try:
                respuesta = cliente.post(self.url + "/auth/v1/token",
                    params={"grant_type": "password"}, headers={"apikey": self._clave},
                    json={"email": correo, "password": clave})
            except (httpx.TimeoutException, httpx.NetworkError, httpx.RemoteProtocolError):
                raise ErrorHTTP(MENSAJE, temporal=True) from None
            except httpx.TransportError:
                raise ErrorHTTP(MENSAJE) from None
        if respuesta.status_code != 200:
            raise AccesoDenegado(DENEGADO)
        try:
            datos = respuesta.json()
        except ValueError:
            raise ErrorHTTP(MENSAJE) from None
        if not isinstance(datos, dict) or not isinstance(datos.get("refresh_token"), str) or not datos["refresh_token"]:
            raise ErrorHTTP(MENSAJE)
        self._token(datos.get("access_token"))
        return datos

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
        """Renueva una sesión de Supabase Auth una sola vez. No usa el login SQLite."""
        if not isinstance(refresh_token, str) or not refresh_token or len(refresh_token) > 4096:
            raise AccesoDenegado(DENEGADO)
        with self._cliente() as cliente:
            try:
                respuesta = cliente.post(self.url + "/auth/v1/token",
                                         params={"grant_type": "refresh_token"},
                                         headers={"apikey": self._clave},
                                         json={"refresh_token": refresh_token})
            except (httpx.TimeoutException, httpx.NetworkError, httpx.RemoteProtocolError):
                raise ErrorHTTP(INCIERTO, resultado_incierto=True) from None
            except httpx.TransportError:
                raise ErrorHTTP(MENSAJE) from None
        if respuesta.status_code != 200:
            raise ErrorHTTP(DENEGADO, respuesta.status_code)
        try:
            datos = respuesta.json()
        except ValueError:
            raise ErrorHTTP(INCIERTO, 200, resultado_incierto=True) from None
        if not isinstance(datos, dict) or not isinstance(datos.get("refresh_token"), str) or not datos["refresh_token"]:
            raise ErrorHTTP(INCIERTO, 200, resultado_incierto=True)
        self._token(datos.get("access_token"))
        return datos

    def _solicitar(self, metodo, ruta, token, parametros=None, datos=None, renovar_token=None):
        token = self._token(token)
        lectura = metodo == "GET"
        max_intentos = 3 if lectura else 1
        renovado = False
        with self._cliente() as cliente:
            for intento in range(1, max_intentos + 1):
                respuesta = None
                try:
                    respuesta = cliente.request(metodo, self.url + "/rest/v1/" + ruta,
                        headers={"apikey": self._clave, "Authorization": f"Bearer {token}",
                                 "Accept": "application/json"}, params=parametros, json=datos)
                except (httpx.TimeoutException, httpx.NetworkError, httpx.RemoteProtocolError) as exc:
                    if fallo_certificado(exc):
                        raise ErrorHTTP(MENSAJE) from None
                    LOG.warning("Fallo de red; intento=%s", intento)
                    if intento == max_intentos:
                        raise ErrorHTTP(MENSAJE if lectura else INCIERTO,
                                        temporal=True, resultado_incierto=not lectura) from None
                except httpx.TransportError:
                    raise ErrorHTTP(MENSAJE if lectura else INCIERTO,
                                    resultado_incierto=not lectura) from None
                else:
                    codigo = respuesta.status_code
                    if codigo in EXITO:
                        if codigo == 204 or not respuesta.content:
                            return None
                        try:
                            return respuesta.json()
                        except ValueError:
                            raise ErrorHTTP(MENSAJE if lectura else INCIERTO, codigo,
                                            resultado_incierto=not lectura) from None
                    codigo_servidor = "NO_DISPONIBLE"

                    try:
                        detalle = respuesta.json()

                        if isinstance(detalle, dict):
                            valor = detalle.get("code")

                            if isinstance(valor, str) and re.fullmatch(
                                r"(?:[A-Z0-9]{5}|PGRST[0-9]{3})",
                                valor,
                            ):
                                codigo_servidor = valor

                    except ValueError:
                        codigo_servidor = "RESPUESTA_INVALIDA"

                    LOG.warning(
                        "Solicitud no completada | Operación: %s | "
                        "HTTP: %s | Código servidor: %s | Intento: %s",
                        ruta,
                        codigo,
                        codigo_servidor,
                        intento,
                    )
                    if codigo == 401 and lectura and renovar_token is not None and not renovado and intento < max_intentos:
                        renovado = True
                        token = self._token(renovar_token())
                        continue
                    temporal = codigo in TEMPORALES
                    if not temporal or intento == max_intentos:
                        incierto = not lectura and codigo not in {400, 401, 403, 404, 409, 422, 429}
                        mensaje = DENEGADO if codigo in {401, 403} else INCIERTO if incierto else MENSAJE
                        raise ErrorHTTP(mensaje, codigo, temporal, incierto,
                                        self._espera_servidor(respuesta))
                demora = self._demora(respuesta, intento)
                if demora is None:
                    raise ErrorHTTP(MENSAJE, respuesta.status_code if respuesta is not None else None, temporal=True)
                self._esperar(demora)