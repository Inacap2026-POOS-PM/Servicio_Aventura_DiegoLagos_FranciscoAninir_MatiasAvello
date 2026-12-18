"""Inicialización y ejecución de Servicio Aventura."""

import argparse
import os

from pathlib import Path

from dominio.errores import (
    Almacenamiento,
    Configuracion,
    Conflicto,
    DatosInvalidos,
    ErrorHTTP,
)

from infraestructura.registro_tecnico import configurar_registros
from presentacion.mensajes import mostrar_error


def cargar_ventana(exigir=False):
    """Devuelve la función de la ventana si este equipo puede abrirla.

    Si no puede, avisa y devuelve None para seguir con la consola.
    Con --ventana (exigir=True) se informa el error en lugar de cambiar a la consola.
    """
    try:
        from tkinter import TclError, Tk

        from presentacion.ventana_principal import ejecutar
    except ImportError as error:
        motivo = "La ventana necesita Tkinter y customtkinter."
        causa = error
    else:
        try:
            # Comprueba que haya pantalla antes de pedir el inicio de sesión.
            Tk().destroy()
            return ejecutar
        except TclError as error:
            motivo = "No se pudo abrir la ventana en este equipo."
            causa = error

    if exigir:
        raise Configuracion(
            f"{motivo} Revisa la instalación o usa la consola."
        ) from causa

    print(f"{motivo} Se abrirá el menú de consola.")
    return None


def iniciar(
    carpeta,
    configurar=False,
    vincular=False,
    ventana=True,
    exigir_ventana=False,
):

    configurar_registros(carpeta)

    from aplicacion.servicio_acceso import ServicioAcceso
    from aplicacion.servicio_catalogo import ServicioCatalogo
    from aplicacion.servicio_clientes import ServicioClientes
    from aplicacion.servicio_reservas import ServicioReservas
    from aplicacion.servicio_usuarios import ServicioUsuarios

    from infraestructura.seguridad import Seguridad

    from presentacion.consola_acceso import (
        alta_inicial,
        ejecutar,
    )

    from sqlite.conexion_sql import ConexionSQL

    base = ConexionSQL(
        carpeta
        / "datos_locales"
        / "viajes_aventura.sqlite3"
    )

    if configurar:
        Seguridad.preparar_entorno(
            carpeta,
            base.ruta,
        )

    seguridad = Seguridad.cargar(carpeta)

    base.inicializar()

    acceso = ServicioAcceso(base)

    usuarios = ServicioUsuarios(
        acceso,
        seguridad,
    )

    existe = usuarios.revisar_instalacion()

    if configurar:

        if existe:
            print("La cuenta inicial ya está creada.")
            return

        alta_inicial(usuarios)
        return

    if not existe:

        print(
            "La instalación todavía no está configurada. "
            "Utiliza --configurar."
        )

        return

    # La ventana es la opción predeterminada. Vincular Supabase siempre usa la consola.
    abrir_menu = ejecutar

    if ventana and not vincular:
        abrir_menu = cargar_ventana(exigir_ventana) or ejecutar

    from dotenv import load_dotenv

    from infraestructura.repositorio_sincronizacion import (
        RepositorioSincronizacion,
    )

    load_dotenv(
        carpeta / ".env",
        interpolate=False,
    )

    clientes = ServicioClientes(
        acceso,
        seguridad,
    )

    catalogo = ServicioCatalogo(acceso, seguridad=seguridad)

    usar_remoto = (
        vincular
        or os.getenv("AVENTURA_SINCRONIZAR") == "1"
        or RepositorioSincronizacion.existe_vinculo(base)
    )

    if not usar_remoto:

        reservas = ServicioReservas(
            acceso,
            seguridad,
        )

        abrir_menu(
            acceso,
            usuarios,
            clientes,
            reservas,
            catalogo,
        )

        return

    from aplicacion.servicio_reservas_remotas import (
        ServicioReservasRemotas,
    )

    from infraestructura.conexion_supabase import (
        ConexionSupabase,
    )

    from infraestructura.sincronizador_supabase import (
        SincronizadorSupabase,
    )

    from presentacion.configurar_sincronizacion import (
        vincular_equipo,
    )

    if vincular:
        vincular_equipo(
            acceso,
            base,
            seguridad,
            carpeta,
        )
        return

    remoto = ConexionSupabase.desde_entorno()

    sincronizador = SincronizadorSupabase(
        base,
        seguridad,
        remoto,
    )

    reservas = ServicioReservasRemotas(
        acceso,
        seguridad,
        sincronizador,
    )

    usuarios.al_cambiar_cuenta = sincronizador.avisar_cambio_cuenta
    sincronizador.iniciar(monitor=abrir_menu is not ejecutar)

    try:

        abrir_menu(
            acceso,
            usuarios,
            clientes,
            reservas,
            catalogo,
        )

    finally:

        sincronizador.detener()


def ejecutar_aplicacion():

    parser = argparse.ArgumentParser(
        description="Sistema Servicio Aventura"
    )

    parser.add_argument(
        "--configurar",
        action="store_true",
        help="Configurar el sistema y crear la cuenta inicial.",
    )

    parser.add_argument(
        "--vincular-supabase",
        action="store_true",
        help="Vincular esta instalación con su proyecto de Supabase.",
    )

    parser.add_argument(
        "--ventana",
        action="store_true",
        help=(
            "Exigir la ventana gráfica. Sin opciones ya se abre la ventana, "
            "pero si no está disponible se usa la consola."
        ),
    )

    parser.add_argument(
        "--consola",
        action="store_true",
        help="Usar el menú de consola en lugar de la ventana gráfica.",
    )

    opciones = parser.parse_args()

    if (
        opciones.configurar
        and opciones.vincular_supabase
    ):
        parser.error(
            "Configura la cuenta local antes "
            "de vincular Supabase."
        )

    if opciones.ventana and opciones.consola:
        parser.error("Elige --ventana o --consola, no las dos.")

    try:

        iniciar(
            Path(__file__).resolve().parents[1],
            opciones.configurar,
            opciones.vincular_supabase,
            ventana=not opciones.consola,
            exigir_ventana=opciones.ventana,
        )

    except ModuleNotFoundError as error:

        dependencia = (
            error.name or ""
        ).split(".")[0]

        if dependencia in {
            "bcrypt",
            "cryptography",
            "dotenv",
            "httpx",
            "httpcore",
            "cffi",
            "_cffi_backend",
        }:

            print(
                "Faltan dependencias necesarias. "
                "Revisa la instalación del sistema."
            )

        else:

            print(
                "La instalación está incompleta. "
                "Contacta al responsable del sistema."
            )

        return 1

    except (
        Almacenamiento,
        Configuracion,
        Conflicto,
        DatosInvalidos,
        ErrorHTTP,
    ) as error:

        mostrar_error(error)
        return 1

    except (EOFError, KeyboardInterrupt):

        print("\nOperación interrumpida.")
        return 130

    return 0