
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


def iniciar(carpeta, configurar=False, vincular=False, ventana=False):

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

    if ventana:
        try:
            from presentacion.ventana_principal import ejecutar
        except ImportError as error:
            raise Configuracion(
                "La ventana necesita Tkinter y customtkinter. "
                "Revisa la instalación o usa la consola."
            ) from error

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

        ejecutar(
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

    sincronizador.iniciar()

    try:

        ejecutar(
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
        help="Abrir la interfaz gráfica. Sin esta opción se usa la consola.",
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

    try:

        iniciar(
            Path(__file__).resolve().parents[1],
            opciones.configurar,
            opciones.vincular_supabase,
            opciones.ventana,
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