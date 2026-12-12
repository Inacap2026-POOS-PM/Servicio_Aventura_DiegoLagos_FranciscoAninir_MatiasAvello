
"""Conexiones, transacciones y errores de SQLite."""

import logging
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

from dominio.errores import Almacenamiento, Conflicto

ESQUEMA = Path(__file__).with_name("esquema_local.sql")
LOG = logging.getLogger("infraestructura.sqlite.conexion_sql")


MENSAJES_INTEGRIDAD = {
    sqlite3.SQLITE_CONSTRAINT_UNIQUE:
        "Ya existe un registro con esos datos.",

    sqlite3.SQLITE_CONSTRAINT_PRIMARYKEY:
        "El identificador ya está registrado.",

    sqlite3.SQLITE_CONSTRAINT_FOREIGNKEY:
        "La operación entra en conflicto con un registro relacionado.",

    sqlite3.SQLITE_CONSTRAINT_NOTNULL:
        "Falta información obligatoria.",

    sqlite3.SQLITE_CONSTRAINT_CHECK:
        "Los datos no cumplen las restricciones del sistema.",
}


MENSAJES_ALMACENAMIENTO = {
    sqlite3.SQLITE_BUSY:
        "La base está ocupada. Espera un momento y vuelve a intentar.",

    sqlite3.SQLITE_LOCKED:
        "Existe un bloqueo en la base. Vuelve a intentar.",

    sqlite3.SQLITE_FULL:
        "No hay espacio de almacenamiento suficiente.",

    sqlite3.SQLITE_READONLY:
        "No se puede escribir en la base. Revisa los permisos del equipo.",

    sqlite3.SQLITE_CANTOPEN:
        "No se pudo abrir la base local. Revisa la instalación y sus permisos.",

    sqlite3.SQLITE_CORRUPT:
        "La base local presenta problemas de integridad. Contacta al responsable.",

    sqlite3.SQLITE_IOERR:
        "Se produjo un problema de lectura o escritura en el almacenamiento.",

    sqlite3.SQLITE_NOTADB:
        "El archivo de base local no es válido. Contacta al responsable.",

    sqlite3.SQLITE_PERM:
        "No hay permisos suficientes para acceder a la base local.",
}


def registrar_error(error):
    codigo = getattr(error, "sqlite_errorcode", 0) or 0

    LOG.warning(
        "Error SQLite | Tipo: %s | Código: %s",
        type(error).__name__,
        codigo,
    )

    return codigo


class ConexionSQL:
    def __init__(self, ruta, espera=5.0):
        self.ruta = Path(ruta)
        self.espera = espera

    @contextmanager
    def transaccion(self, escritura=True):
        try:
            with closing(sqlite3.connect(
                self.ruta,
                timeout=self.espera,
                isolation_level=None,
            )) as con:

                con.row_factory = sqlite3.Row
                con.execute("PRAGMA foreign_keys = ON")

                with con:
                    con.execute(
                        "BEGIN IMMEDIATE" if escritura else "BEGIN"
                    )

                    yield con

        except sqlite3.IntegrityError as error:
            codigo = registrar_error(error)

            mensaje = MENSAJES_INTEGRIDAD.get(
                codigo,
                "Los datos entran en conflicto con un registro existente o relacionado.",
            )

            raise Conflicto(mensaje) from error

        except sqlite3.OperationalError as error:
            codigo = registrar_error(error)

            mensaje = MENSAJES_ALMACENAMIENTO.get(
                codigo & 255,
                "No se pudo completar la operación en la base local. Contacta al responsable.",
            )

            raise Almacenamiento(mensaje) from error

        except sqlite3.DatabaseError as error:
            codigo = registrar_error(error)

            mensaje = MENSAJES_ALMACENAMIENTO.get(
                codigo & 255,
                "No se pudo leer o guardar la información local. Contacta al responsable.",
            )

            raise Almacenamiento(mensaje) from error

        except sqlite3.Error as error:
            registrar_error(error)

            raise Almacenamiento(
                "No se pudo completar la operación local. Contacta al responsable."
            ) from error

    def inicializar(self):
        if sqlite3.sqlite_version_info < (3, 37):
            raise Almacenamiento(
                "Esta instalación necesita SQLite 3.37 o posterior. Actualiza Python y vuelve a intentar."
            )

        try:
            self.ruta.parent.mkdir(
                mode=0o700,
                parents=True,
                exist_ok=True,
            )

            esquema = ESQUEMA.read_text(encoding="utf-8")

        except (OSError, UnicodeError) as error:
            LOG.warning(
                "Error al preparar la base | Tipo: %s",
                type(error).__name__,
            )

            raise Almacenamiento(
                "No se pudo preparar la base. Revisa la instalación y sus permisos."
            ) from error

        with self.transaccion() as con:
            version = con.execute(
                "PRAGMA user_version"
            ).fetchone()[0]

            if version == 1:
                return

            if version or con.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' LIMIT 1"
            ).fetchone():

                raise Almacenamiento(
                    "La base pertenece a otra versión. Consulta al responsable antes de continuar."
                )

            sentencia = ""

            for linea in esquema.splitlines(keepends=True):
                sentencia += linea

                if sqlite3.complete_statement(sentencia):
                    con.execute(sentencia)
                    sentencia = ""

            if sentencia.strip():
                raise Almacenamiento(
                    "El esquema de la instalación está incompleto."
                )

            con.execute("PRAGMA user_version = 1")
