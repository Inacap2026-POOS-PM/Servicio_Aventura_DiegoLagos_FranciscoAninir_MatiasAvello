
"""Persistencia parametrizada del catálogo turístico."""

from infraestructura.repositorio_base import RepositorioBase


class RepositorioCatalogo:
    """Gestiona la persistencia de los elementos del catálogo."""

    destinos = RepositorioBase(
        "destino",
        "id_destino",
    )

    guias = RepositorioBase(
        "guia",
        "id_guia",
    )

    paquetes = RepositorioBase(
        "paquete",
        "id_paquete",
    )

    recorrido = RepositorioBase(
        "paquete_destino",
        "id_paquete",
        "id_destino",
    )

    salidas = RepositorioBase(
        "salida",
        "id_salida",
    )

    @staticmethod
    def listar_destinos(con, solo_disponibles=True):
        """Consulta los destinos según su disponibilidad."""

        if solo_disponibles:
            return con.execute(
                """
                SELECT
                    id_destino,
                    nombre,
                    descripcion,
                    ubicacion,
                    disponible,
                    entrada_clp
                FROM destino
                WHERE disponible = 1
                ORDER BY nombre COLLATE NOCASE, id_destino
                """
            ).fetchall()

        return con.execute(
            """
            SELECT
                id_destino,
                nombre,
                descripcion,
                ubicacion,
                disponible,
                entrada_clp
            FROM destino
            ORDER BY nombre COLLATE NOCASE, id_destino
            """
        ).fetchall()

    @staticmethod
    def actualizar_destino(con, identificador, datos):
        """Actualiza un destino sin modificar su identificador."""

        parametros = {
            **datos,
            "id_destino": identificador,
        }

        con.execute(
            """
            UPDATE destino
            SET
                nombre = :nombre,
                descripcion = :descripcion,
                ubicacion = :ubicacion,
                disponible = :disponible,
                entrada_clp = :entrada_clp
            WHERE id_destino = :id_destino
            """,
            parametros,
        )

    @staticmethod
    def retirar_destino(con, identificador):
        """Retira un destino sin eliminar su información."""

        con.execute(
            """
            UPDATE destino
            SET disponible = 0
            WHERE id_destino = ?
            """,
            (identificador,),
        )

    @staticmethod
    def destino_utilizado(con, identificador):
        """Comprueba si algún paquete utiliza el destino."""

        fila = con.execute(
            """
            SELECT 1
            FROM paquete_destino
            WHERE id_destino = ?
            LIMIT 1
            """,
            (identificador,),
        ).fetchone()

        return fila is not None

    @staticmethod
    def destinos_de_paquete(con, id_paquete):
        """Consulta los destinos de un paquete en orden de visita."""

        return con.execute(
            """
            SELECT d.*
            FROM paquete_destino AS pd
            JOIN destino AS d ON d.id_destino = pd.id_destino
            WHERE pd.id_paquete = ?
            ORDER BY pd.orden_visita
            """,
            (id_paquete,),
        ).fetchall()

    @staticmethod
    def actualizar_paquete(con, id_paquete, nombre, descripcion):
        """Actualiza los textos de un paquete."""

        con.execute(
            """
            UPDATE paquete
            SET nombre = ?, descripcion = ?
            WHERE id_paquete = ?
            """,
            (nombre, descripcion, id_paquete),
        )

    @staticmethod
    def retirar_paquete(con, id_paquete):
        """Retira un paquete sin eliminar su información."""

        con.execute(
            """
            UPDATE paquete
            SET activo = 0
            WHERE id_paquete = ?
            """,
            (id_paquete,),
        )

    @staticmethod
    def paquete_con_salidas(con, id_paquete):
        """Comprueba si el paquete tiene salidas, vigentes o pasadas."""

        fila = con.execute(
            """
            SELECT 1
            FROM salida
            WHERE id_paquete = ?
            LIMIT 1
            """,
            (id_paquete,),
        ).fetchone()

        return fila is not None

    @staticmethod
    def borrar_recorrido(con, id_paquete):
        """Quita los destinos asociados a un paquete."""

        con.execute(
            """
            DELETE FROM paquete_destino
            WHERE id_paquete = ?
            """,
            (id_paquete,),
        )

    @staticmethod
    def eliminar_paquete(con, id_paquete):
        """Elimina un paquete previamente autorizado."""

        con.execute(
            """
            DELETE FROM paquete
            WHERE id_paquete = ?
            """,
            (id_paquete,),
        )

    @staticmethod
    def listar_guias(con):
        return con.execute("""
            SELECT id_guia, nombre_cif, telefono_cif, correo_cif, dias_habilitados
            FROM guia ORDER BY id_guia
        """).fetchall()

    @staticmethod
    def agenda_guia(con, id_guia):
        """Consulta las fechas en que el guía ya tiene salidas."""

        return con.execute(
            """
            SELECT inicio, termino
            FROM salida
            WHERE id_guia = ?
            """,
            (id_guia,),
        ).fetchall()

    @staticmethod
    def listar_salidas(con):
        """Consulta todas las salidas con el nombre de su paquete."""

        return con.execute(
            """
            SELECT
                s.id_salida,
                s.id_paquete,
                s.inicio,
                s.termino,
                s.lugar,
                s.precio_clp,
                s.entradas_clp,
                s.cupo_maximo,
                s.estado,
                p.nombre AS paquete,
                p.activo AS paquete_activo
            FROM salida AS s
            JOIN paquete AS p ON p.id_paquete = s.id_paquete
            ORDER BY s.inicio, s.id_salida
            """
        ).fetchall()

    @staticmethod
    def tiene_vinculo_remoto(con):
        """Comprueba si la instalación está vinculada a Supabase."""

        existe = con.execute(
            """
            SELECT 1
            FROM sqlite_master
            WHERE type = 'table'
              AND name = 'configuracion_sincronizacion'
            """
        ).fetchone()

        if existe is None:
            return False

        vinculada = con.execute(
            """
            SELECT 1
            FROM configuracion_sincronizacion
            WHERE vinculada = 1
            LIMIT 1
            """
        ).fetchone()

        return vinculada is not None

    @staticmethod
    def eliminar_destino(con, identificador):
        """Elimina un destino previamente autorizado."""

        con.execute(
            """
            DELETE FROM destino
            WHERE id_destino = ?
            """,
            (identificador,),
        )

    @staticmethod
    def ids_paquetes(con):
        return [fila[0] for fila in con.execute(
            "SELECT id_paquete FROM paquete ORDER BY nombre, id_paquete"
        )]
