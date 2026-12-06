import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

from dominio.errores import Almacenamiento, Conflicto

ESQUEMA = Path(__file__).with_name("esquema_local.sql")


class ConexionSQL:
    def __init__(self, ruta, espera=5.0):
        self.ruta = Path(ruta)
        self.espera = espera

    @contextmanager
    def transaccion(self, escritura=True):
        try:
            with closing(sqlite3.connect(self.ruta, timeout=self.espera, isolation_level=None)) as con:
                con.row_factory = sqlite3.Row
                con.execute("PRAGMA foreign_keys = ON")
                with con:
                    con.execute("BEGIN IMMEDIATE" if escritura else "BEGIN")
                    yield con
        except sqlite3.IntegrityError as exc:
            raise Conflicto("Los datos entran en conflicto con un registro existente o relacionado.") from exc
        except sqlite3.OperationalError as exc:
            if (getattr(exc, "sqlite_errorcode", 0) & 255) in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
                raise Almacenamiento("La base está ocupada. Espera un momento y vuelve a intentar.") from exc
            raise Almacenamiento("No se pudo acceder a la base local. Revisa el espacio y los permisos del equipo.") from exc
        except sqlite3.DatabaseError as exc:
            raise Almacenamiento("No se pudo leer o guardar la información local. Solicita ayuda al responsable.") from exc

    def inicializar(self):
        if sqlite3.sqlite_version_info < (3, 37):
            raise Almacenamiento("Esta instalación necesita SQLite 3.37 o posterior. Actualiza Python y vuelve a intentar.")
        try:
            self.ruta.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            esquema = ESQUEMA.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            raise Almacenamiento("No se pudo preparar la base. Revisa la instalación y sus permisos.") from exc

        with self.transaccion() as con:
            version = con.execute("PRAGMA user_version").fetchone()[0]
            if version == 1:
                return
            if version or con.execute("SELECT 1 FROM sqlite_master WHERE type='table' LIMIT 1").fetchone():
                raise Almacenamiento("La base pertenece a otra versión. Consulta al responsable antes de continuar.")
            sentencia = ""
            for linea in esquema.splitlines(keepends=True):
                sentencia += linea
                if sqlite3.complete_statement(sentencia):
                    con.execute(sentencia)
                    sentencia = ""
            if sentencia.strip():
                raise Almacenamiento("El esquema de la instalación está incompleto.")
            con.execute("PRAGMA user_version = 1")