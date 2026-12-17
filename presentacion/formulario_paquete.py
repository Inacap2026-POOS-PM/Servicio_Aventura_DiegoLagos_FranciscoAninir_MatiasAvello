"""Catálogo de administración y consulta para vendedores."""
from datetime import date

from dominio.destino import (normalizar_nombre_destino, normalizar_descripcion_destino,
                              normalizar_ubicacion_destino)
from dominio.errores import DatosInvalidos
from dominio.salida import Salida, validar_gasto_clp, validar_margen
from presentacion.formulario_reserva import leer_entero, leer_opcion
from presentacion.mensajes import clp, mostrar_error
from presentacion.validaciones_formulario import leer_validado


def campo(etiqueta, validar):
    return leer_validado(etiqueta, validar, cancelable=True)


def convertir_fecha(texto):
    try:
        valor = date.fromisoformat(texto)
    except ValueError as error:
        raise DatosInvalidos("Usa el formato AAAA-MM-DD.") from error
    if valor.isoformat() != texto:
        raise DatosInvalidos("Usa el formato AAAA-MM-DD.")
    return valor


def fecha(mensaje):
    return convertir_fecha(campo(mensaje + " (AAAA-MM-DD): ", convertir_fecha))


def _numero(texto):
    if not texto.isascii() or not texto.isdigit() or len(texto) > 19:
        raise DatosInvalidos("Ingresa un número entero válido.")
    return int(texto)


def _gasto(mensaje):
    texto = leer_validado(mensaje, lambda v: validar_gasto_clp(_numero(v)),
                          cancelable=True, cancelacion="x")
    return _numero(texto)


def convertir_margen(texto):
    try:
        valor = float(texto.replace(",", "."))
    except ValueError as error:
        raise DatosInvalidos("Revisa el porcentaje.") from error
    validar_margen(valor)
    return valor


def _listar_paquetes(catalogo):
    paquetes = catalogo.listar_paquetes()
    for p in paquetes:
        estado = "activo" if p.activo else "retirado"
        lugares = ", ".join(d.nombre for d in p.destinos)
        print(f"{p.id_paquete}. {p.nombre} ({estado}) · {lugares} · entradas {clp(p.calcular_entradas())}")
    if not paquetes:
        print("Aún no hay paquetes.")
    return paquetes


def _recorrido(catalogo, editar):
    codigo = None
    if editar:
        if not _listar_paquetes(catalogo):
            return
        codigo = leer_entero("ID del paquete: ")
    disponibles = {d.id_destino: d for d in catalogo.listar_destinos()}
    if not disponibles:
        print("Primero registra un destino disponible.")
        return
    for i, d in disponibles.items():
        print(f"{i}. {d.nombre} · entrada {clp(d.entrada_clp)}")

    def ids(texto):
        valores = [_numero(v.strip()) for v in texto.split(",")]
        if len(set(valores)) != len(valores) or not set(valores) <= disponibles.keys():
            raise DatosInvalidos("Selecciona destinos de la lista sin repetir.")
        return valores

    recorrido = ids(campo("IDs en orden, separados por coma: ", ids))
    nombre = campo("Nombre: ", normalizar_nombre_destino)
    detalle = campo("Descripción: ", normalizar_descripcion_destino)
    if editar:
        catalogo.modificar_paquete(codigo, nombre, detalle, recorrido)
        print("Paquete actualizado.")
    else:
        print("Paquete registrado con ID", catalogo.crear_paquete(nombre, detalle, recorrido))


def mostrar_salidas(salidas):
    for s in salidas:
        lugares = ", ".join(f"{d.nombre} ({clp(d.entrada_clp)})" for d in s.destinos)
        print(f"ID {s.id_salida} · {s.paquete} · {s.inicio} al {s.termino} · {s.lugar}")
        print(f"Recorrido y entradas a tarifa actual: {lugares}")
        print(f"Total de entradas incluido al publicar: {clp(s.entradas_clp)} por persona.")
        if sum(d.entrada_clp for d in s.destinos) != s.entradas_clp:
            print("Las tarifas cambiaron. Se mantiene el precio publicado de la salida.")
        print(f"Cupos libres: {s.cupos_disponibles()} · Precio por persona: {clp(s.precio_clp)}")
    if not salidas:
        print("No hay salidas para esta consulta.")
    return bool(salidas)


def filtrar_salidas(consultar):
    """Cada rol consulta con su propio método autorizado del catálogo."""
    desde = fecha("Desde")
    hasta = fecha("Hasta")
    while hasta < desde:
        mostrar_error(DatosInvalidos("La fecha final debe ser igual o posterior a la inicial."))
        hasta = fecha("Hasta")
    cupos = leer_entero("Cupos requeridos: ")
    mostrar_salidas(consultar(desde, hasta, cupos))


def _programar(catalogo, reutilizar):
    if reutilizar:
        if not mostrar_salidas(catalogo.historial_salidas()):
            return
        anterior = leer_entero("ID de la salida anterior: ")
        nueva = catalogo.reutilizar_salida(anterior, fecha("Inicio"), fecha("Término"))
    else:
        if not _listar_paquetes(catalogo):
            return
        guias = catalogo.listar_guias()
        if not guias:
            print("Primero registra un guía.")
            return
        paquete = leer_entero("ID del paquete activo: ")
        for guia in guias:
            print(f"{guia.id_guia}. {guia.nombre} · {', '.join(guia.dias_habilitados)}")
        guia_id = leer_entero("ID del guía: ")
        salida = Salida(fecha("Inicio"), fecha("Término"),
                        campo("Lugar de encuentro: ", normalizar_ubicacion_destino),
                        leer_entero("Capacidad: "), _gasto("Gasto por persona en CLP: "),
                        _gasto("Gasto fijo total en CLP: "), leer_entero("Pasajeros previstos: "),
                        convertir_margen(leer_validado("Margen en %: ", convertir_margen,
                                              cancelable=True, cancelacion="x")))
        nueva = catalogo.programar_salida(paquete, guia_id, salida)
    print("Salida publicada con ID", nueva)
    mostrar_salidas([s for s in catalogo.historial_salidas() if s.id_salida == nueva])


def menu_paquetes(catalogo):
    print("1. Crear paquete   2. Listar   3. Programar salida   4. Reutilizar salida")
    print("5. Modificar paquete   6. Retirar   7. Eliminar   8. Filtrar salidas")
    opcion = leer_opcion("Opción: ", set("12345678"), "Selecciona una opción de la lista.")
    if opcion in ("1", "5"):
        _recorrido(catalogo, opcion == "5")
    elif opcion == "2":
        _listar_paquetes(catalogo)
    elif opcion in ("3", "4"):
        _programar(catalogo, opcion == "4")
    elif opcion == "8":
        filtrar_salidas(catalogo.filtrar_salidas)
    elif _listar_paquetes(catalogo):
        identificador = leer_entero("ID del paquete: ")
        accion = "retirar" if opcion == "6" else "eliminar definitivamente"
        if leer_opcion(f"¿Confirmas {accion} este paquete? [s/N] ", {"s","n",""}, "Usa s o n.") == "s":
            metodo = catalogo.retirar_paquete if opcion == "6" else catalogo.eliminar_paquete
            metodo(identificador)
            print("Operación realizada.")
