
import os
import shutil
from presentacion.entrada_segura import leer_contrasena as getpass
from presentacion.mensajes import mostrar_error
from pathlib import Path
from tempfile import TemporaryDirectory

from dotenv import dotenv_values, set_key

from dominio.errores import (
    AccesoDenegado,
    Almacenamiento,
    Configuracion,
    Conflicto,
    DatosInvalidos,
    ErrorHTTP,
)
from dominio.usuario import Rol
from infraestructura.conexion_supabase import ConexionSupabase
from infraestructura.sincronizador_supabase import SincronizadorSupabase


def obtener_configuracion(carpeta):
    """Obtiene la configuración existente o la solicita por consola."""
    ruta = carpeta / ".env"

    config = (
        dotenv_values(ruta, interpolate=False)
        if ruta.is_file()
        else {}
    )

    url = (
        os.getenv("SUPABASE_URL")
        or config.get("SUPABASE_URL")
        or input("URL del proyecto Supabase: ").strip()
    )

    clave = (
        os.getenv("SUPABASE_PUBLISHABLE_KEY")
        or config.get("SUPABASE_PUBLISHABLE_KEY")
        or getpass("Publishable Key de Supabase: ").strip()
    )

    certificado = (
        os.getenv("SUPABASE_SSLROOTCERT")
        or config.get("SUPABASE_SSLROOTCERT")
    )

    remoto = ConexionSupabase(
        url,
        clave,
        carpeta / certificado if certificado else None,
    )

    return remoto, clave


def vincular_equipo(acceso, base, seguridad, carpeta):
    """Autoriza y configura la sincronización de la instalación."""
    carpeta = Path(carpeta)
    ruta = carpeta / ".env"

    try:
        print("\nConfiguración de Supabase - Servicio Aventura")

        usuario = acceso.iniciar_sesion(
            input("Superadministrador local: ").strip(),
            getpass("Contraseña local: "),
        )

        if usuario.rol is not Rol.SUPERADMINISTRADOR:
            raise AccesoDenegado("Operación no autorizada.")

        remoto, clave_publicable = obtener_configuracion(carpeta)

        sincronizador = SincronizadorSupabase(
            base,
            seguridad,
            remoto,
        )

        correo = input(
            "Correo de sincronización: "
        ).strip()

        clave_remota = getpass(
            "Contraseña de sincronización: "
        )

        if acceso.actual().rol is not Rol.SUPERADMINISTRADOR:
            raise AccesoDenegado("Operación no autorizada.")

        with TemporaryDirectory(
            prefix=".env.",
            dir=carpeta,
        ) as temporal:

            archivo = Path(temporal) / ".env"

            if ruta.is_file():
                shutil.copyfile(ruta, archivo)
            else:
                archivo.touch(mode=0o600)

            set_key(
                str(archivo),
                "SUPABASE_URL",
                remoto.url,
            )

            set_key(
                str(archivo),
                "SUPABASE_PUBLISHABLE_KEY",
                clave_publicable,
            )

            set_key(
                str(archivo),
                "AVENTURA_SINCRONIZAR",
                "1",
            )

            try:
                sincronizador.vincular(correo, clave_remota)
            finally:
                clave_remota = None

            os.replace(archivo, ruta)

        print("\nEquipo vinculado correctamente.")
        print("Configuración privada guardada.")
        print("Ya puedes iniciar la aplicación.")

    except (
            AccesoDenegado,
            Almacenamiento,
            Configuracion,
            Conflicto,
            DatosInvalidos,
            ErrorHTTP,
        ) as error:
            mostrar_error(error)

    except (OSError, UnicodeError):
            mostrar_error(
                Configuracion(
                    "No se pudo leer o guardar la configuración privada. "
                    "Revisa los permisos del equipo."
                )
            )

    finally:
        acceso.cerrar_sesion()
