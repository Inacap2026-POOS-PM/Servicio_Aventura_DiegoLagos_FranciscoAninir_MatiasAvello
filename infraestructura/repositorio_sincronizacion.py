"""Persistencia de la cola local. Tokens y solicitudes se guardan cifrados."""

import sqlite3
from pathlib import Path
from uuid import uuid4

from dominio.errores import Almacenamiento, Configuracion

CONSULTAS_CATALOGO = {
    "usuario": """SELECT id_usuario, nombre_usuario, nombre_cif, telefono_cif,
        correo_cif, rol, activo, version_acceso FROM usuario ORDER BY id_usuario""",
    "cliente": "SELECT * FROM cliente ORDER BY id_cliente",
    "destino": "SELECT * FROM destino ORDER BY id_destino",
    "guia": "SELECT * FROM guia ORDER BY id_guia",
    "paquete": "SELECT * FROM paquete ORDER BY id_paquete",
    "salida": "SELECT * FROM salida ORDER BY id_salida",
    "paquete_destino": "SELECT * FROM paquete_destino ORDER BY id_paquete, orden_visita",
}


class RepositorioSincronizacion:
    def __init__(self, base):
        self.base = base

    def inicializar(self):
        ruta = Path(__file__).resolve().parents[1] / "sqlite" / "sincronizacion_local.sql"
        try:
            contenido = ruta.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            raise Almacenamiento("No se pudo preparar la sincronización.") from exc
        with self.base.transaccion() as con:
            sentencia = ""
            for linea in contenido.splitlines(keepends=True):
                sentencia += linea
                if sqlite3.complete_statement(sentencia):
                    con.execute(sentencia)
                    sentencia = ""
            if sentencia.strip():
                raise Configuracion("La instalación de sincronización está incompleta.")
            con.execute("INSERT OR IGNORE INTO configuracion_sincronizacion (id, origen) VALUES (1, ?)", (str(uuid4()),))

    @staticmethod
    def configuracion(con):
        return con.execute("SELECT * FROM configuracion_sincronizacion WHERE id = 1").fetchone()

    @staticmethod
    def existe_vinculo(base):
        with base.transaccion(False) as con:
            existe = con.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'configuracion_sincronizacion'").fetchone()
            return bool(existe and con.execute("SELECT 1 FROM configuracion_sincronizacion WHERE vinculada = 1").fetchone())

    @staticmethod
    def guardar_credencial(con, proyecto, refresh_cif):
        con.execute("""UPDATE configuracion_sincronizacion
            SET proyecto = ?, refresh_cif = ?, vinculada = 1 WHERE id = 1
        """, (proyecto, refresh_cif))

    @staticmethod
    def solicitud(con, codigo):
        return con.execute("SELECT * FROM solicitud_remota WHERE codigo = ?", (codigo,)).fetchone()

    @staticmethod
    def insertar(con, codigo, vendedor, cliente, salida, solicitud_cif):
        con.execute("""INSERT INTO solicitud_remota (codigo, id_vendedor, id_cliente, id_salida, solicitud_cif)
            VALUES (?, ?, ?, ?, ?)""", (codigo, vendedor, cliente, salida, solicitud_cif))

    @staticmethod
    def pendientes(con, ahora, limite=20):
        return con.execute("""SELECT * FROM solicitud_remota
            WHERE estado = 'pendiente' AND proximo_intento <= ?
            ORDER BY rowid LIMIT ?""", (ahora, limite)).fetchall()

    @staticmethod
    def contar_pendientes(con):
        # Incluye también los reintentos aplazados y las filas fuera del lote.
        return con.execute(
            "SELECT COUNT(*) FROM solicitud_remota WHERE estado = 'pendiente'"
        ).fetchone()[0]

    @staticmethod
    def catalogo(con):
        return {tabla: [dict(fila) for fila in con.execute(sql).fetchall()]
                for tabla, sql in CONSULTAS_CATALOGO.items()}

    @staticmethod
    def aplazar(con, codigo, hasta):
        con.execute("""UPDATE solicitud_remota SET intentos = intentos + 1,
            proximo_intento = ? WHERE codigo = ? AND estado = 'pendiente'""", (hasta, codigo))

    @staticmethod
    def finalizar(con, codigo, estado, respuesta_cif):
        con.execute("""UPDATE solicitud_remota SET estado = ?, respuesta_cif = ?
            WHERE codigo = ? AND estado = 'pendiente'""", (estado, respuesta_cif, codigo))

    @staticmethod
    def por_vendedor(con, vendedor):
        return con.execute("""SELECT codigo, estado, fecha FROM solicitud_remota
            WHERE id_vendedor = ? ORDER BY fecha DESC, codigo DESC LIMIT 20""", (vendedor,)).fetchall()