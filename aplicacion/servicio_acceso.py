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
        # Permite hacer la misma comprobación bcrypt para un usuario inexistente.
        self._hash_neutro = Seguridad.hashear("A1" + secrets.token_urlsafe(24))

    def iniciar_sesion(self, usuario, clave):
        self.cerrar_sesion()
        nombre = usuario.strip().lower() if isinstance(usuario, str) else ""
        if not nombre.isascii() or len(nombre) > 40:
            nombre = ""
        exito = None
        with self.base.transaccion() as con:
            fila = RepositorioUsuarios.por_nombre(con, nombre)
            ahora = self._reloj()
            bloqueada = bool(fila and (fila["bloqueo_hasta"] or 0) > ahora)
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
            raise AccesoDenegado(AVISO_ACCESO)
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