
import argparse
from pathlib import Path

from dominio.errores import Almacenamiento, Configuracion, Conflicto, DatosInvalidos


def iniciar(carpeta, configurar=False):

    from aplicacion.servicio_acceso import ServicioAcceso
    from aplicacion.servicio_clientes import ServicioClientes
    from aplicacion.servicio_reservas import ServicioReservas
    from aplicacion.servicio_usuarios import ServicioUsuarios
    from infraestructura.seguridad import Seguridad
    from presentacion.consola_acceso import alta_inicial, ejecutar
    from sqlite.conexion_sql import ConexionSQL

    base = ConexionSQL(
        carpeta / "datos_locales" / "viajes_aventura.sqlite3"
    )

    if configurar:
        Seguridad.preparar_entorno(carpeta, base.ruta)

    seguridad = Seguridad.cargar(carpeta)

    base.inicializar()

    acceso = ServicioAcceso(base)

    usuarios = ServicioUsuarios(acceso, seguridad)

    existe = usuarios.revisar_instalacion()

    if configurar:

        if existe:
            print("La cuenta inicial ya está creada.")
            return

        alta_inicial(usuarios)

    elif not existe:

        print(
            "La instalación todavía no está configurada. "
            "Utiliza --configurar."
        )

    else:

        clientes = ServicioClientes(acceso, seguridad)
        reservas = ServicioReservas(acceso, seguridad)
        ejecutar(acceso, usuarios, clientes, reservas)


def ejecutar_aplicacion():

    parser = argparse.ArgumentParser(
        description="Sistema Servicio Aventura"
    )

    parser.add_argument(
        "--configurar",
        action="store_true",
        help="Configurar el sistema y crear la cuenta inicial."
    )

    opciones = parser.parse_args()

    try:

        iniciar(
            Path(__file__).resolve().parents[1],
            opciones.configurar
        )

    except ModuleNotFoundError as error:

        dependencia = (error.name or "").split(".")[0]

        if dependencia in {
            "bcrypt",
            "cryptography",
            "dotenv",
            "cffi",
            "_cffi_backend"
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

    except (Almacenamiento, Configuracion, Conflicto, DatosInvalidos) as error:

        print(error)
        return 1

    except (EOFError, KeyboardInterrupt):

        print("\nOperación interrumpida.")
        return 130

    return 0