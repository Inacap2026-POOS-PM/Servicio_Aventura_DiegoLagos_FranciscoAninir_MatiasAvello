import hmac

from dominio.errores import AccesoDenegado, Configuracion, Conflicto, DatosInvalidos
from dominio.usuario import DatosCuenta, Rol
from infraestructura.repositorio_usuarios import RepositorioUsuarios


class ServicioUsuarios:
    def __init__(self, acceso, seguridad):
        self.acceso = acceso
        self.base = acceso.base
        self.seguridad = seguridad
        self.repo = RepositorioUsuarios()
        # El arranque remoto conecta este aviso en memoria después de vincular.
        self.al_cambiar_cuenta = None

    def _avisar_cambio(self):
        if self.al_cambiar_cuenta is not None:
            self.al_cambiar_cuenta()

    def revisar_instalacion(self):
        """Verifica las dos claves contra un registro existente antes de operar."""
        with self.base.transaccion(escritura=False) as con:
            fila = self.repo.inicial(con)
            if fila is None:
                if self.repo.hay_cuentas(con):
                    raise Configuracion("Falta la cuenta inicial. Solicita una revisión de la instalación.")
                return False
            correo = self.seguridad.descifrar(fila["correo_cif"])
            if not hmac.compare_digest(self.seguridad.indice("correo", correo), fila["correo_idx"]):
                raise Configuracion("La clave de búsqueda no corresponde a esta base local.")
            return True

    def _proteger(self, datos):
        if not isinstance(datos, DatosCuenta):
            raise DatosInvalidos("Completa los datos de la cuenta.")
        datos = datos.normalizados()
        return (datos.nombre_usuario, self.seguridad.cifrar(datos.nombre),
                self.seguridad.cifrar(datos.telefono), self.seguridad.cifrar(datos.correo),
                self.seguridad.indice("correo", datos.correo))

    def _autorizar(self, con):
        if not self.acceso.exigir_sesion(con).puede_administrar_cuentas():
            raise AccesoDenegado("Tu cuenta no tiene permiso para administrar usuarios.")

    @staticmethod
    def _rol_asignable(rol):
        try:
            elegido = Rol(rol)
        except (TypeError, ValueError) as exc:
            raise DatosInvalidos("Selecciona vendedor o administrador.") from exc
        if elegido is Rol.SUPERADMINISTRADOR:
            raise AccesoDenegado("El rol inicial está reservado para la primera cuenta.")
        return elegido

    def _cuenta_editable(self, con, identificador):
        if type(identificador) is not int or not 1 <= identificador <= 2**63 - 1:
            raise DatosInvalidos("Selecciona una cuenta válida.")
        fila = self.repo.por_id(con, identificador)
        if fila is None:
            raise DatosInvalidos("La cuenta seleccionada ya no está disponible.")
        if fila["rol"] == Rol.SUPERADMINISTRADOR.value:
            raise AccesoDenegado("La cuenta inicial está protegida.")
        return fila

    def crear_superadministrador(self, datos, clave):
        with self.base.transaccion() as con:
            if self.repo.hay_cuentas(con):
                raise Conflicto("La cuenta inicial ya está creada. Inicia sesión.")
            return self.repo.crear(con, self._proteger(datos), Rol.SUPERADMINISTRADOR, self.seguridad.hashear(clave))

    def crear_usuario(self, datos, rol, clave):
        with self.base.transaccion() as con:
            self._autorizar(con)
            resultado = self.repo.crear(con, self._proteger(datos), self._rol_asignable(rol),
                                        self.seguridad.hashear(clave))
        self._avisar_cambio()
        return resultado

    def modificar(self, identificador, datos, rol, clave_nueva=None):
        with self.base.transaccion() as con:
            self._autorizar(con)
            self._cuenta_editable(con, identificador)
            hash_nuevo = None if clave_nueva is None else self.seguridad.hashear(clave_nueva)
            self.repo.actualizar(con, identificador, self._proteger(datos), self._rol_asignable(rol), hash_nuevo)
        self._avisar_cambio()

    def desactivar(self, identificador):
        with self.base.transaccion() as con:
            self._autorizar(con)
            self._cuenta_editable(con, identificador)
            self.repo.desactivar(con, identificador)
        self._avisar_cambio()

    def listar(self):
        with self.base.transaccion(escritura=False) as con:
            self._autorizar(con)
            return self.repo.listar(con)

    def datos_edicion(self, identificador):
        with self.base.transaccion(escritura=False) as con:
            self._autorizar(con)
            fila = self._cuenta_editable(con, identificador)
            datos = DatosCuenta(fila["nombre_usuario"], self.seguridad.descifrar(fila["nombre_cif"]),
                                self.seguridad.descifrar(fila["telefono_cif"]),
                                self.seguridad.descifrar(fila["correo_cif"]))
            return datos, Rol(fila["rol"])

    def mi_perfil(self):
        """Datos de la propia cuenta (RF30). Cualquier rol activo los ve; nunca los de otra cuenta."""
        with self.base.transaccion(escritura=False) as con:
            usuario = self.acceso.exigir_sesion(con)
            fila = self.repo.por_id(con, usuario.id_usuario)
            descifrar = self.seguridad.descifrar
            datos = DatosCuenta(fila["nombre_usuario"], descifrar(fila["nombre_cif"]),
                                descifrar(fila["telefono_cif"]), descifrar(fila["correo_cif"]))
            return datos, usuario.rol

    def cambiar_clave(self, actual, nueva, confirmacion):
        """RF30: exige la clave actual, una nueva válida y su confirmación. El rol no cambia.
        Al terminar se cierra la sesión para entrar con la nueva clave."""
        with self.base.transaccion() as con:
            usuario = self.acceso.exigir_sesion(con)
            fila = self.repo.por_id(con, usuario.id_usuario)
            if not self.seguridad.verificar(actual, fila["hash_clave"]):
                raise DatosInvalidos("La contraseña actual no es correcta.")
            if not isinstance(nueva, str) or nueva != confirmacion:
                raise DatosInvalidos("Las contraseñas no coinciden.")
            self.repo.cambiar_clave(con, usuario.id_usuario, self.seguridad.hashear(nueva))
        self._avisar_cambio()
        self.acceso.cerrar_sesion()