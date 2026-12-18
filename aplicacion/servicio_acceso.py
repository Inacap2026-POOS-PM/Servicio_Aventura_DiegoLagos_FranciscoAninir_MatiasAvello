from collections import OrderedDict
import math
import secrets
import time

from dominio.errores import AccesoDenegado
from infraestructura.repositorio_usuarios import RepositorioUsuarios, usuario_publico
from infraestructura.seguridad import Seguridad

AVISO_ACCESO = "No se pudo iniciar sesión. Revisa tus datos o vuelve a intentar más tarde."
AVISO_SESION = "Tu sesión ha finalizado. Inicia sesión nuevamente."
LIMITE_FALLOS = 3
BLOQUEO_SEGUNDOS = 300
INACTIVIDAD_SEGUNDOS = 900


class ServicioAcceso:
    def __init__(self, base, reloj=time.time, actividad=time.monotonic):
        self.base = base
        self._reloj = reloj
        self._actividad = actividad
        self._sesion = None
        # Solo avisos de esta ejecución. El bloqueo real permanece en SQLite.
        self._intentos_visuales = OrderedDict()
        # Permite hacer la misma comprobación bcrypt para un usuario inexistente.
        self._hash_neutro = Seguridad.hashear("A1" + secrets.token_urlsafe(24))

    @staticmethod
    def _nombre(usuario):
        nombre = usuario.strip().lower() if isinstance(usuario, str) else ""
        return nombre if nombre.isascii() and len(nombre) <= 40 else ""

    def segundos_bloqueo(self, usuario):
        """Solo lee avisos ya emitidos, sin consultar cuentas al escribir."""
        _, hasta = self._intentos_visuales.get(self._nombre(usuario), (0, 0))
        return min(BLOQUEO_SEGUNDOS, max(0, math.ceil(hasta - self._reloj())))

    def _anotar_rechazo(self, nombre, ahora, hasta):
        if not nombre:
            return
        # Reproducir la espera también para nombres desconocidos o inactivos.
        fallos, anterior = self._intentos_visuales.pop(nombre, (0, 0))
        if anterior and anterior <= ahora:
            fallos = 0
        if anterior <= ahora:
            fallos += 1
        if not hasta:
            hasta = anterior if anterior > ahora else 0
            if not hasta and fallos >= LIMITE_FALLOS:
                hasta = math.ceil(ahora + BLOQUEO_SEGUNDOS)
        self._intentos_visuales[nombre] = (fallos, hasta)
        if len(self._intentos_visuales) > 256:
            self._intentos_visuales.popitem(last=False)

    def iniciar_sesion(self, usuario, clave):
        self.cerrar_sesion()
        nombre = self._nombre(usuario)
        exito = None
        with self.base.transaccion() as con:
            fila = RepositorioUsuarios.por_nombre(con, nombre)
            ahora = self._reloj()
            bloqueada = bool(fila and (fila["bloqueo_hasta"] or 0) > ahora)
            hasta = fila["bloqueo_hasta"] if bloqueada else None
            habilitada = bool(fila and fila["activo"] and not bloqueada)
            hash_guardado = fila["hash_clave"] if habilitada else self._hash_neutro
            coincide = Seguridad.verificar(clave, hash_guardado)
            if habilitada:
                if coincide:
                    RepositorioUsuarios.registrar_intentos(con, fila["id_usuario"], 0, None)
                    exito = usuario_publico(fila), fila["version_acceso"]
                else:
                    previos = 0 if fila["bloqueo_hasta"] is not None else fila["fallos"]
                    fallos = previos + 1
                    hasta = math.ceil(ahora + BLOQUEO_SEGUNDOS) if fallos >= LIMITE_FALLOS else None
                    RepositorioUsuarios.registrar_intentos(con, fila["id_usuario"], fallos, hasta)
        # Los fallos deben quedar guardados antes de devolver el rechazo.
        if exito is None:
            self._anotar_rechazo(nombre, ahora, hasta)
            raise AccesoDenegado(AVISO_ACCESO)
        self._intentos_visuales.pop(nombre, None)
        persona, version = exito
        self._sesion = (persona.id_usuario, version, self._actividad())
        return persona

    def exigir_sesion(self, con):
        if self._sesion is None:
            raise AccesoDenegado(AVISO_SESION)
        identificador, version, anterior = self._sesion
        ahora = self._actividad()
        fila = RepositorioUsuarios.por_id(con, identificador)
        if (ahora - anterior >= INACTIVIDAD_SEGUNDOS or fila is None
                or not fila["activo"] or version != fila["version_acceso"]):
            self.cerrar_sesion()
            raise AccesoDenegado(AVISO_SESION)
        self._sesion = (identificador, version, ahora)
        return usuario_publico(fila)

    def actual(self):
        with self.base.transaccion(escritura=False) as con:
            return self.exigir_sesion(con)

    def cerrar_sesion(self):
        self._sesion = None
