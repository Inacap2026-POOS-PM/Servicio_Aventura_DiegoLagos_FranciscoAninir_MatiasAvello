
"""Formulario de registro y confirmación de reservas."""

from dominio.cliente import normalizar_rut
from dominio.errores import (
    Almacenamiento,
    Configuracion,
    Conflicto,
    DatosInvalidos,
)
from dominio.pago import (
    Pago,
    validar_entero_positivo,
)
from dominio.reserva import (
    PrecioActualizado,
    SalidaNoDisponible,
    SinCupos,
    SolicitudReserva,
    normalizar_observaciones,
)

from presentacion.formulario_cliente import SOLICITAR_RUT
from presentacion.mensajes import mostrar_error
from presentacion.validaciones_formulario import (
    FormularioCancelado,
    leer_validado,
)


MEDIOS_PAGO = {
    "1": "efectivo",
    "2": "debito",
    "3": "credito",
    "4": "transferencia",
}

OPCIONES_MOVILIZACION = {
    "s": True,
    "n": False,
    "": None,
}

AVISO_RESERVA = (
    "No se pudo completar la operación. "
    "Revisa los datos e inténtalo nuevamente."
)


def leer_entero(mensaje, validador=None):
    """Solicita un número entero positivo dentro del rango permitido."""

    def validar(texto):

        if (
            not texto.isascii()
            or not texto.isdigit()
            or len(texto) > 19
        ):
            raise DatosInvalidos(
                "Ingresa un número entero positivo válido."
            )

        numero = int(texto)

        validar_entero_positivo(numero)

        if validador is not None:
            validador(numero)

    texto = leer_validado(
        mensaje,
        validar,
        cancelable=True,
    )

    return int(texto)


def leer_opcion(mensaje, opciones, error):
    """Solicita una opción incluida en las alternativas permitidas."""

    def validar(valor):

        if valor.lower() not in opciones:
            raise DatosInvalidos(error)

    return leer_validado(
        mensaje,
        validar,
        cancelable=True,
    ).lower()


def leer_cliente(clientes):
    """Busca un cliente registrado mediante su RUT."""

    while True:

        rut = leer_validado(
            SOLICITAR_RUT,
            normalizar_rut,
            cancelable=True,
        )

        cliente = clientes.buscar_por_rut(rut)

        if cliente is not None:
            return cliente

        mostrar_error(
            DatosInvalidos(
                "No se encontró un cliente registrado con ese RUT."
            )
        )

        print(
            "Ingresa otro RUT o selecciona 0 "
            "para volver al menú.\n"
        )


def leer_cotizacion(reservas):
    """Selecciona una salida disponible y una cantidad válida."""

    while True:

        salida = leer_entero(
            "ID de la salida elegida: "
        )

        try:
            disponibilidad = reservas.cotizar(
                salida,
                1,
            )

        except (SalidaNoDisponible, SinCupos) as error:
            mostrar_error(error)

            print(
                "Selecciona otra salida.\n"
            )

            continue

        while True:

            print(
                "Cupos disponibles según el registro local: "
                f"{disponibilidad.cupos_disponibles}"
            )

            cantidad = leer_entero(
                "Cantidad de cupos: "
            )

            try:
                return reservas.cotizar(
                    salida,
                    cantidad,
                )

            except SinCupos as error:

                mostrar_error(error)

                try:
                    disponibilidad = reservas.cotizar(
                        salida,
                        1,
                    )

                except (
                    SinCupos,
                    SalidaNoDisponible,
                ) as error_disponibilidad:

                    mostrar_error(error_disponibilidad)

                    print(
                        "Selecciona otra salida.\n"
                    )

                    break

                print(
                    "Reduce la cantidad de cupos "
                    "e inténtalo nuevamente.\n"
                )

            except SalidaNoDisponible as error:

                mostrar_error(error)

                print(
                    "Selecciona otra salida.\n"
                )

                break

            except DatosInvalidos as error:

                mostrar_error(error)

                print(
                    "Por favor, inténtalo nuevamente.\n"
                )


def leer_pago(total_clp):
    """Solicita el medio y el importe completo del pago."""

    opcion = leer_opcion(
        "Medio de pago: 1 Efectivo / 2 Débito / "
        "3 Crédito / 4 Transferencia: ",
        MEDIOS_PAGO,
        "Selecciona un medio de pago disponible.",
    )

    medio = MEDIOS_PAGO[opcion]

    def validar_monto(monto):
        Pago(monto, medio).validar_importe(
            total_clp
        )

    monto = leer_entero(
        "Importe del pago completo, en pesos sin puntos: ",
        validar_monto,
    )

    return Pago(
        monto_clp=monto,
        medio=medio,
    )


def registrar_reserva(clientes, reservas):
    """Registra una reserva después de validar y confirmar sus datos."""

    try:

        print("\n--- REGISTRAR RESERVA ---")

        print(
            "Ingresa 0 en cualquier campo "
            "para cancelar y volver al menú.\n"
        )

        cliente = leer_cliente(clientes)

        cotizacion = leer_cotizacion(reservas)

        print(
            f"\nPrecio por persona: "
            f"${cotizacion.precio_unit_clp:,} CLP"
        )

        print(
            f"Total de la reserva: "
            f"${cotizacion.total_clp:,} CLP"
        )

        pago = leer_pago(
            cotizacion.total_clp
        )

        observaciones = leer_validado(
            "Observaciones (opcional): ",
            normalizar_observaciones,
            cancelable=True,
        )

        opcion_mov = leer_opcion(
            "Movilización (opcional): "
            "s / n / Enter sin informar: ",
            OPCIONES_MOVILIZACION,
            "Ingresa s, n o presiona Enter.",
        )

        solicitud = SolicitudReserva(
            id_salida=cotizacion.id_salida,
            id_cliente=cliente.id_cliente,
            cantidad=cotizacion.cantidad,
            precio_unit_clp=cotizacion.precio_unit_clp,
            pago=pago,
            observaciones=observaciones,
            movilizacion=OPCIONES_MOVILIZACION[opcion_mov],
        ).validada()

        print("\n--- RESUMEN DE LA RESERVA ---")

        print(
            f"Cliente: "
            f"{cliente.nombre} {cliente.apellido}"
        )

        print(
            f"Salida: {solicitud.id_salida}"
        )

        print(
            f"Cupos solicitados: {solicitud.cantidad}"
        )

        print(
            f"Total: ${cotizacion.total_clp:,} CLP"
        )

        print(
            f"Medio de pago: {pago.medio.capitalize()}"
        )

        mensaje = (
            "¿Guardar la solicitud y registrar el pago "
            "cuando se confirme? [s/N]: "
            if hasattr(reservas, "sincronizador")
            else "¿Confirmas la reserva y el pago completo? [s/N]: "
        )

        confirmacion = leer_opcion(
            mensaje,
            {"s", "n", ""},
            "Ingresa s para confirmar o n para cancelar.",
        )

        if confirmacion != "s":

            print(
                "\nOperación cancelada. "
                "No se registró una venta."
            )

            return

        reserva = reservas.confirmar(solicitud)

        if reserva.estado == "pendiente":

            print(
                "\nSolicitud guardada en el equipo."
            )

            print(
                f"Referencia: {reserva.codigo}"
            )

            print(
                "Pendiente de confirmación: "
                "no hay un pago registrado "
                "ni cupos asignados."
            )

            print(
                "La solicitud se procesará automáticamente "
                "cuando el servicio de sincronización "
                "esté disponible."
            )

            print(
                "Mantén la aplicación abierta y consulta "
                "la opción 4 para conocer su estado."
            )

            return

        if reserva.estado == "requiere_revision":

            print(
                "\nNo se confirmó la reserva. "
                "Consulta su estado y revisa las condiciones."
            )

            return

        print(
            "\nReserva confirmada correctamente."
        )

        print(
            f"Código: {reserva.codigo}"
        )

        print(
            f"Cupos: {reserva.cantidad_inicial}"
        )

        print(
            f"Total: ${reserva.total_clp:,} CLP"
        )

    except FormularioCancelado:

        print(
            "\nFormulario cancelado. "
            "No se registró una venta."
        )

    except SinCupos as error:

        mostrar_error(error)

    except SalidaNoDisponible as error:

        mostrar_error(error)

    except PrecioActualizado as error:

        mostrar_error(error)

    except (
        DatosInvalidos,
        Almacenamiento,
        Configuracion,
        Conflicto,
    ) as error:

        mostrar_error(error)
