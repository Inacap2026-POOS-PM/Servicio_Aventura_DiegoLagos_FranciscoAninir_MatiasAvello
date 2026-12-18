"""Atención de solicitudes y devoluciones en el registro de la agencia."""
from presentacion.mensajes import clp
from dominio.reserva import normalizar_codigo, normalizar_observaciones
from presentacion.formulario_paquete import campo
from presentacion.formulario_reserva import leer_entero, leer_opcion


def _mostrar(dato):
    print(f"Devolución registrada por {clp(dato.monto_clp)} al medio {dato.medio}. "
          f"Cupos activos: {dato.cupos_activos}.")


def gestionar_reserva(servicio):
    opcion = leer_opcion("1. Corregir observaciones   2. Cancelar cupos: ", {"1", "2"}, "Usa 1 o 2.")
    codigo = normalizar_codigo(campo("Código de reserva: ", normalizar_codigo))
    servicio.verificar_gestion(codigo)
    if opcion == "1":
        texto = campo("Nuevas observaciones: ", normalizar_observaciones)
        servicio.corregir_observaciones(codigo, texto)
        print("Observaciones actualizadas.")
        return
    cantidad = leer_entero("Cupos que solicita cancelar el cliente: ")
    motivo = campo("Motivo informado por el cliente: ", normalizar_observaciones)
    print("La parcial se aplica de inmediato si faltan 48 horas o más para la salida. "
          "La total, o la parcial con menos de 48 horas, requiere aprobación.")
    if leer_opcion("¿Confirmas la solicitud del cliente? [s/N] ", {"s","n",""}, "Usa s o n.") == "s":
        resultado = servicio.cancelar(codigo, cantidad, motivo)
        if resultado is None:
            print("Solicitud pendiente. Los cupos se mantienen hasta su aprobación.")
        else:
            _mostrar(resultado)


def resolver_solicitudes(servicio):
    casos = {f["id_cancelacion"]: f for f in servicio.pendientes()}
    if not casos:
        print("No hay solicitudes pendientes.")
        return
    for i, caso in casos.items():
        plazo = "En plazo" if servicio.en_plazo(caso["inicio"]) else "Fuera de plazo"
        print(f"{i}. {caso['codigo']} · {caso['cantidad']} cupos · Solicitud {caso['fecha']} · "
              f"Inicio {caso['inicio']} · {plazo} · {caso['motivo']}")
    ident = leer_entero("ID de solicitud: ")
    if ident not in casos:
        print("Elige una solicitud pendiente.")
        return
    if servicio.en_plazo(casos[ident]["inicio"]):
        opcion = leer_opcion("1. Aprobar y devolver   2. Rechazar: ", {"1","2"}, "Usa 1 o 2.")
    else:
        print("La salida ya comenzó. Solo puedes rechazar la solicitud.")
        opcion = leer_opcion("2. Rechazar   0. Volver: ", {"0", "2"}, "Usa 2 o 0.")
        if opcion == "0":
            return
    if leer_opcion("¿Confirmas la decisión? [s/N] ", {"s","n",""}, "Usa s o n.") != "s":
        return
    resultado = servicio.resolver(casos[ident]["codigo"], ident, opcion == "1")
    if resultado is not None:
        _mostrar(resultado)
    else:
        print("Solicitud rechazada. Se mantiene la reserva.")
