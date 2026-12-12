"""Formulario por consola reutilizable mientras se integra la interfaz gráfica."""
from presentacion.mensajes import mostrar_error
from dominio.errores import Almacenamiento, Configuracion, Conflicto, DatosInvalidos
from dominio.pago import Pago
from dominio.reserva import PrecioActualizado, SalidaNoDisponible, SinCupos, SolicitudReserva
from presentacion.formulario_cliente import SOLICITAR_RUT

AVISO_RESERVA = "No se pudo completar la operación. Revisa los datos e inténtalo nuevamente."


def leer_entero(mensaje):
    texto = input(mensaje).strip()
    if not texto.isascii() or not texto.isdigit() or len(texto) > 19:
        raise DatosInvalidos("Revisa los datos de la operación.")
    return int(texto)


def registrar_reserva(clientes, reservas):
    try:
        cliente = clientes.buscar_por_rut(input(SOLICITAR_RUT))
        if cliente is None:
            print("Primero registra al cliente para poder reservar.")
            return
        salida = leer_entero("ID de la salida elegida: ")
        cantidad = leer_entero("Cantidad de cupos: ")
        cotizacion = reservas.cotizar(salida, cantidad)
        print(f"Precio por persona: ${cotizacion.precio_unit_clp:,} CLP")
        print(f"Total de la reserva: ${cotizacion.total_clp:,} CLP")
        medios = {"1": "efectivo", "2": "debito", "3": "credito", "4": "transferencia"}
        opcion = input("Medio de pago: 1 Efectivo / 2 Débito / 3 Crédito / 4 Transferencia: ").strip()
        if opcion not in medios:
            raise DatosInvalidos("Selecciona un medio de pago disponible.")
        monto = leer_entero("Importe del pago completo, en pesos sin puntos: ")
        observaciones = input("Observaciones (opcional): ")
        opcion_mov = input("Movilización (opcional): s / n / Enter sin informar: ").strip().lower()
        opciones_mov = {"s": True, "n": False, "": None}
        if opcion_mov not in opciones_mov:
            raise DatosInvalidos("Revisa la opción de movilización.")
        solicitud = SolicitudReserva(
            id_salida=salida, id_cliente=cliente.id_cliente, cantidad=cantidad,
            precio_unit_clp=cotizacion.precio_unit_clp, pago=Pago(monto, medios[opcion]),
            observaciones=observaciones, movilizacion=opciones_mov[opcion_mov],
        ).validada()
        mensaje = ("¿Guardar la solicitud y registrar el pago cuando se confirme? [s/N]: "
                   if hasattr(reservas, "sincronizador") else "¿Confirmas la reserva y el pago completo? [s/N]: ")
        if input(mensaje).strip().lower() != "s":
            print("Operación cancelada. No se registró una venta.")
            return
        reserva = reservas.confirmar(solicitud)
        if reserva.estado == "pendiente":
            print(f"Solicitud guardada en el equipo. Referencia: {reserva.codigo}")
            print("Pendiente de confirmación: no hay un pago registrado ni cupos asignados.")
            print("Con la aplicación abierta, se enviará cuando vuelva la conexión.")
            return
        if reserva.estado == "requiere_revision":
            print("No se confirmó la reserva. Consulta su estado y revisa las condiciones.")
            return
        print(f"Reserva confirmada. Código: {reserva.codigo}")
        print(f"Cupos: {reserva.cantidad_inicial}. Total: ${reserva.total_clp:,} CLP")
    except SinCupos:
        print("No hay cupos suficientes. Consulta otra salida o reduce la cantidad.")
    except SalidaNoDisponible:
        print("La salida ya no está disponible. Selecciona otra.")
    except PrecioActualizado:
        print("El precio cambió. Consulta nuevamente antes de confirmar.")
    except (
        DatosInvalidos,
        Almacenamiento,
        Configuracion,
        Conflicto,
    ) as error:
        mostrar_error(error)