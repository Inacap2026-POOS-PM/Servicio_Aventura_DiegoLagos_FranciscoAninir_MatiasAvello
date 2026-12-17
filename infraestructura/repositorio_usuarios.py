import sqlite3

from dominio.errores import Conflicto
from dominio.usuario import Rol, Usuario


def usuario_publico(fila):
    return Usuario(fila["id_usuario"], fila["nombre_usuario"], Rol(fila["rol"]), bool(fila["activo"]))


class RepositorioUsuarios:
    @staticmethod
    def inicial(con):
        return con.execute("SELECT * FROM usuario WHERE rol = 'superadministrador'").fetchone()

    @staticmethod
    def hay_cuentas(con):
        return con.execute("SELECT 1 FROM usuario LIMIT 1").fetchone() is not None

    @staticmethod
    def por_nombre(con, nombre):
        return con.execute("SELECT * FROM usuario WHERE nombre_usuario = ?", (nombre,)).fetchone()

    @staticmethod
    def por_id(con, identificador):
        return con.execute("SELECT * FROM usuario WHERE id_usuario = ?", (identificador,)).fetchone()

    @staticmethod
    def listar(con):
        filas = con.execute("SELECT id_usuario, nombre_usuario, rol, activo FROM usuario ORDER BY nombre_usuario")
        return [usuario_publico(fila) for fila in filas]

    @staticmethod
    def crear(con, datos, rol, hash_clave):
        try:
            cursor = con.execute(
                """INSERT INTO usuario (nombre_usuario, nombre_cif, telefono_cif, correo_cif,
                           correo_idx, rol, hash_clave) VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (*datos, rol.value, hash_clave),
            )
        except sqlite3.IntegrityError as exc:
            raise Conflicto("No se pudo registrar la cuenta. Comprueba que el usuario y el correo sean únicos.") from exc
        return cursor.lastrowid

    @staticmethod
    def actualizar(con, identificador, datos, rol, hash_nuevo):
        try:
            con.execute(
                """UPDATE usuario SET nombre_usuario=?, nombre_cif=?, telefono_cif=?, correo_cif=?,
                          correo_idx=?, rol=?, hash_clave=coalesce(?, hash_clave),
                          version_acceso=version_acceso+1 WHERE id_usuario=?""",
                (*datos, rol.value, hash_nuevo, identificador),
            )
        except sqlite3.IntegrityError as exc:
            raise Conflicto("No se pudo modificar la cuenta. Revisa el usuario y el correo.") from exc

    @staticmethod
    def desactivar(con, identificador):
        con.execute("UPDATE usuario SET activo=0, version_acceso=version_acceso+1 WHERE id_usuario=?", (identificador,))

    @staticmethod
    def cambiar_clave(con, identificador, hash_nuevo):
        # Sube la versión: las sesiones abiertas con la clave anterior dejan de valer.
        con.execute("UPDATE usuario SET hash_clave=?, version_acceso=version_acceso+1 WHERE id_usuario=?",
                    (hash_nuevo, identificador))

    @staticmethod
    def registrar_intentos(con, identificador, fallos, hasta):
        con.execute("UPDATE usuario SET fallos=?, bloqueo_hasta=? WHERE id_usuario=?", (fallos, hasta, identificador))