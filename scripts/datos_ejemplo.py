
"""Generación segura e idempotente de datos de prueba."""

import json

from datetime import date, timedelta
from pathlib import Path

from aplicacion.servicio_acceso import ServicioAcceso
from aplicacion.servicio_usuarios import ServicioUsuarios

from dominio.errores import (
    AccesoDenegado,
    Almacenamiento,
    Configuracion,
    Conflicto,
    DatosInvalidos,
)
from dominio.guia import DIAS_SEMANA, Guia
from dominio.usuario import Rol

from infraestructura.registro_tecnico import configurar_registros
from infraestructura.repositorio_catalogo import RepositorioCatalogo
from infraestructura.seguridad import Seguridad

from presentacion.entrada_segura import leer_contrasena
from presentacion.mensajes import mostrar_error

from sqlite.conexion_sql import ConexionSQL


RAIZ = Path(__file__).resolve().parents[1]

NOMBRE_PAQUETE = "[PRUEBA] Recorrido Aventura"

PRECIO_CLP = 20_000


def obtener_salidas(con, id_paquete):
    """Consulta las salidas asociadas al paquete de ejemplo."""

    filas = con.execute(
        """
        SELECT
            id_salida,
            inicio,
            termino,
            cupo_maximo,
            precio_clp,
            estado
        FROM salida
        WHERE id_paquete = ?
        ORDER BY id_salida
        """,
        (id_paquete,),
    ).fetchall()

    return [dict(fila) for fila in filas]


def crear_destinos(con, repositorio):
    """Registra dos destinos ficticios."""

    primero = repositorio.destinos.insertar(
        con,
        {
            "nombre": "[PRUEBA] Destino Natural",
            "descripcion": "Destino ficticio para pruebas.",
            "ubicacion": "Ubicación de ejemplo A",
            "disponible": 1,
            "entrada_clp": 5_000,
        },
    )

    segundo = repositorio.destinos.insertar(
        con,
        {
            "nombre": "[PRUEBA] Destino Cultural",
            "descripcion": "Destino ficticio para pruebas.",
            "ubicacion": "Ubicación de ejemplo B",
            "disponible": 1,
            "entrada_clp": 7_000,
        },
    )

    return primero, segundo


def crear_guia(con, repositorio, seguridad):
    """Registra un guía ficticio con sus datos protegidos."""

    guia = Guia(
        nombre="Guía de Ejemplo",
        telefono="+56900000000",
        correo="guia@example.invalid",
        dias_habilitados=DIAS_SEMANA,
    ).normalizado()

    return repositorio.guias.insertar(
        con,
        {
            "nombre_cif": seguridad.cifrar(
                guia.nombre
            ),
            "telefono_cif": seguridad.cifrar(
                guia.telefono
            ),
            "correo_cif": seguridad.cifrar(
                guia.correo
            ),
            "dias_habilitados": json.dumps(
                guia.dias_habilitados,
                ensure_ascii=False,
                separators=(",", ":"),
            ),
        },
    )


def crear_paquete(con, repositorio, destinos):
    """Crea un paquete y relaciona sus destinos."""

    id_paquete = repositorio.paquetes.insertar(
        con,
        {
            "nombre": NOMBRE_PAQUETE,
            "descripcion": (
                "Paquete ficticio para pruebas de "
                "reservas, pagos y sincronización."
            ),
            "activo": 1,
        },
    )

    for orden, id_destino in enumerate(
        destinos,
        start=1,
    ):

        repositorio.recorrido.insertar(
            con,
            {
                "id_paquete": id_paquete,
                "id_destino": id_destino,
                "orden_visita": orden,
            },
        )

    return id_paquete


def crear_salida(
    con,
    repositorio,
    id_paquete,
    id_guia,
    fecha,
    cupos,
):
    """Crea una salida publicada con capacidad controlada."""

    return repositorio.salidas.insertar(
        con,
        {
            "id_paquete": id_paquete,
            "id_guia": id_guia,
            "inicio": fecha.isoformat(),
            "termino": fecha.isoformat(),
            "lugar": "Punto de encuentro de prueba",
            "cupo_maximo": cupos,
            "estado": "publicada",
            "entradas_clp": 12_000,
            "gasto_var_clp": 2_000,
            "gasto_fijo_clp": 1_000 * cupos,
            "pax_previstos": cupos,
            "margen_pct": 25.0,
            "precio_clp": PRECIO_CLP,
        },
    )


def generar_datos(base, seguridad, acceso):
    """Genera los datos dentro de una única transacción."""

    repositorio = RepositorioCatalogo()

    with base.transaccion() as con:

        usuario = acceso.exigir_sesion(con)

        if usuario.rol is not Rol.SUPERADMINISTRADOR:
            raise AccesoDenegado(
                "Solo el superadministrador puede "
                "generar los datos de ejemplo."
            )

        existentes = con.execute(
            """
            SELECT id_paquete
            FROM paquete
            WHERE nombre = ?
            """,
            (NOMBRE_PAQUETE,),
        ).fetchall()

        if len(existentes) > 1:
            raise Conflicto(
                "Existe más de un paquete de prueba. "
                "Revisa los registros antes de continuar."
            )

        if existentes:

            id_paquete = existentes[0]["id_paquete"]

            salidas = obtener_salidas(
                con,
                id_paquete,
            )

            capacidades = sorted(
                salida["cupo_maximo"]
                for salida in salidas
            )

            if capacidades != [1, 10]:
                raise Conflicto(
                    "Los datos de prueba existentes "
                    "no coinciden con la configuración esperada."
                )

            return False, salidas

        destinos = crear_destinos(
            con,
            repositorio,
        )

        id_guia = crear_guia(
            con,
            repositorio,
            seguridad,
        )

        id_paquete = crear_paquete(
            con,
            repositorio,
            destinos,
        )

        hoy = date.today()

        crear_salida(
            con,
            repositorio,
            id_paquete,
            id_guia,
            hoy + timedelta(days=30),
            10,
        )

        crear_salida(
            con,
            repositorio,
            id_paquete,
            id_guia,
            hoy + timedelta(days=37),
            1,
        )

        salidas = obtener_salidas(
            con,
            id_paquete,
        )

    return True, salidas


def mostrar_salidas(salidas):
    """Muestra los identificadores necesarios para las pruebas."""

    print("\n--- SALIDAS DE EJEMPLO ---")

    for salida in salidas:

        precio = (
            f"{salida['precio_clp']:,}"
            .replace(",", ".")
        )

        print("\n" + "-" * 40)

        print(
            f"ID de salida: {salida['id_salida']}"
        )

        print(
            f"Fecha: {salida['inicio']}"
        )

        print(
            f"Capacidad inicial: {salida['cupo_maximo']}"
        )

        print(
            f"Precio por persona: ${precio} CLP"
        )

        print(
            f"Estado: {salida['estado']}"
        )

        if salida["inicio"] <= date.today().isoformat():
            print(
                "Aviso: esta salida ya comenzó o venció."
            )

    print("\n" + "-" * 40)


def main():
    """Ejecuta el asistente de generación de datos."""

    acceso = None

    try:

        print("\n" + "=" * 45)
        print("       SERVICIO AVENTURA")
        print("       GENERAR DATOS DE PRUEBA")
        print("=" * 45)

        print(
            "\nUtiliza esta herramienta únicamente "
            "en una instalación de desarrollo o pruebas."
        )

        ruta_bd = (
            RAIZ
            / "datos_locales"
            / "viajes_aventura.sqlite3"
        )

        if not ruta_bd.is_file():
            raise Configuracion(
                "Primero configura el sistema "
                "mediante main.py --configurar."
            )

        configurar_registros(RAIZ)

        seguridad = Seguridad.cargar(RAIZ)

        base = ConexionSQL(ruta_bd)
        base.inicializar()

        acceso = ServicioAcceso(base)

        usuarios = ServicioUsuarios(
            acceso,
            seguridad,
        )

        if not usuarios.revisar_instalacion():
            raise Configuracion(
                "Primero crea la cuenta inicial."
            )

        usuario = acceso.iniciar_sesion(
            input("Superadministrador: ").strip(),
            leer_contrasena("Contraseña: "),
        )

        if usuario.rol is not Rol.SUPERADMINISTRADOR:
            raise AccesoDenegado(
                "No tienes permiso para ejecutar esta herramienta."
            )

        while True:

            print("\n1. Generar datos de ejemplo")
            print("0. Cancelar y salir")

            opcion = input(
                "Selecciona una opción: "
            ).strip()

            if opcion == "0":
                print("\nOperación cancelada.")
                return 0

            if opcion == "1":
                break

            mostrar_error(
                DatosInvalidos(
                    "Selecciona una opción válida."
                )
            )

            print(
                "Por favor, inténtalo nuevamente."
            )

        creados, salidas = generar_datos(
            base,
            seguridad,
            acceso,
        )

        if creados:

            print(
                "\nDatos de ejemplo creados correctamente."
            )

        else:

            print(
                "\nLos datos de ejemplo ya existen."
            )

            print(
                "No se generaron registros duplicados."
            )

        mostrar_salidas(salidas)

        return 0

    except (
        AccesoDenegado,
        Almacenamiento,
        Configuracion,
        Conflicto,
        DatosInvalidos,
    ) as error:

        mostrar_error(error)
        return 1

    except (KeyboardInterrupt, EOFError):

        print("\nOperación interrumpida.")
        return 130

    finally:

        if acceso is not None:
            acceso.cerrar_sesion()


if __name__ == "__main__":
    raise SystemExit(main())
