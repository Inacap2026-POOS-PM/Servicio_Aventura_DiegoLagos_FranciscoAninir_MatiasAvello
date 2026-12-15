
"""Formulario de registro y consulta de clientes."""

from aplicacion.servicio_clientes import ClienteYaRegistrado

from dominio.cliente import (
    Cliente,
    normalizar_rut,
    normalizar_correo_cliente,
)
from dominio.datos_contacto import (
    normalizar_nombre,
    normalizar_telefono,
)
from dominio.errores import (
    Almacenamiento,
    Configuracion,
    Conflicto,
    DatosInvalidos,
)

from presentacion.validaciones_formulario import leer_validado
from presentacion.mensajes import etiqueta_persona, mostrar_error


AVISO_CLIENTE = (
    "No se pudo completar la operación. Inténtalo nuevamente."
)

SOLICITAR_RUT = "RUT con guion (ej. 12.345.678-5): "


def gestionar_clientes(opcion, servicio):
    try:
        if opcion == "1":
            print("\n--- REGISTRAR CLIENTE ---")

            cliente = Cliente(
                nombre=leer_validado(
                    "Nombre: ",
                    normalizar_nombre,
                ),
                apellido=leer_validado(
                    "Apellido: ",
                    normalizar_nombre,
                ),
                rut=leer_validado(
                    SOLICITAR_RUT,
                    normalizar_rut,
                ),
                telefono=leer_validado(
                    "Teléfono: ",
                    normalizar_telefono,
                ),
                correo=leer_validado(
                    "Correo (ej. ejemplo@gmail.com): ",
                    normalizar_correo_cliente,
                ),
            )

            servicio.registrar(cliente)

            print(f"\n{etiqueta_persona(cliente)} registrado correctamente.")

        elif opcion == "2":
            print("\n--- BUSCAR CLIENTE ---")

            rut = leer_validado(
                SOLICITAR_RUT,
                normalizar_rut,
            )

            cliente = servicio.buscar_por_rut(rut)

            if cliente is None:
                print("No se encontró un cliente con ese RUT.")
                return

            print(f"\nNombre: {cliente.nombre}")
            print(f"Apellido: {cliente.apellido}")
            print(f"Teléfono: {cliente.telefono}")
            print(f"Correo: {cliente.correo}")

        else:
            mostrar_error(
                DatosInvalidos(
                    "Selecciona una de las opciones del menú."
                )
            )

    except ClienteYaRegistrado:
        mostrar_error(
            ClienteYaRegistrado(
                "El cliente ya está registrado. "
                "Puedes consultarlo por RUT."
            )
        )

    except (
        DatosInvalidos,
        Almacenamiento,
        Configuracion,
        Conflicto,
    ) as error:
        mostrar_error(error)