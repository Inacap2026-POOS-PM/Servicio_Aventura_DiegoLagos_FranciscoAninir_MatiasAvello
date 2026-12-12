
"""Formularios y menú de administración de destinos."""

from dominio.destino import (
    Destino,
    normalizar_nombre_destino,
    normalizar_descripcion_destino,
    normalizar_ubicacion_destino,
    validar_entrada_clp,
)

from dominio.errores import (
    Almacenamiento,
    Configuracion,
    Conflicto,
    DatosInvalidos,
)

from dominio.pago import validar_entero_positivo

from presentacion.mensajes import mostrar_error

from presentacion.validaciones_formulario import (
    FormularioCancelado,
    leer_validado,
)


CANCELACION = ":cancelar"

OPERACION_CANCELADA = "\nOperación cancelada."

ESTADOS = {
    "s": True,
    "n": False,
}


def _leer_campo(etiqueta, validador, anterior=None):
    """Solicita un campo conservando su valor anterior al editar."""

    mensaje = (
        f"{etiqueta} [{anterior}]: "
        if anterior is not None
        else f"{etiqueta}: "
    )

    return leer_validado(
        mensaje,
        validador,
        valor_anterior=anterior,
        cancelable=True,
        cancelacion=CANCELACION,
    )


def _convertir_entero(texto):
    """Convierte únicamente números enteros ASCII."""

    if (
        not texto.isascii()
        or not texto.isdigit()
        or len(texto) > 19
    ):
        raise DatosInvalidos(
            "Ingresa un número entero válido, sin puntos."
        )

    return int(texto)


def _leer_identificador():
    """Solicita un identificador de destino válido."""

    def validar(texto):
        validar_entero_positivo(
            _convertir_entero(texto)
        )

    texto = _leer_campo(
        "ID del destino",
        validar,
    )

    return _convertir_entero(texto)


def _leer_entrada(anterior=None):
    """Solicita un costo de entrada válido, incluyendo cero."""

    def validar(texto):
        validar_entrada_clp(
            _convertir_entero(texto)
        )

    texto = _leer_campo(
        "Costo de entrada CLP (0 si es gratuita)",
        validar,
        str(anterior) if anterior is not None else None,
    )

    return validar_entrada_clp(
        _convertir_entero(texto)
    )


def _validar_respuesta(valor):
    """Valida las respuestas de confirmación."""

    if valor.lower() not in ESTADOS:
        raise DatosInvalidos(
            "Ingresa s para sí o n para no."
        )


def _leer_disponibilidad(anterior=True):
    """Solicita el estado de disponibilidad del destino."""

    texto = _leer_campo(
        "Disponible (s/n)",
        _validar_respuesta,
        "s" if anterior else "n",
    )

    return ESTADOS[texto.lower()]


def _leer_destino(anterior=None):
    """Solicita los datos necesarios para crear o editar."""

    nombre = _leer_campo(
        "Nombre",
        normalizar_nombre_destino,
        anterior.nombre if anterior else None,
    )

    descripcion = _leer_campo(
        "Descripción",
        normalizar_descripcion_destino,
        anterior.descripcion if anterior else None,
    )

    ubicacion = _leer_campo(
        "Ubicación",
        normalizar_ubicacion_destino,
        anterior.ubicacion if anterior else None,
    )

    entrada = _leer_entrada(
        anterior.entrada_clp if anterior else None
    )

    disponible = _leer_disponibilidad(
        anterior.disponible if anterior else True
    )

    return Destino(
        nombre=nombre,
        descripcion=descripcion,
        ubicacion=ubicacion,
        entrada_clp=entrada,
        disponible=disponible,
        id_destino=anterior.id_destino if anterior else None,
    ).normalizado()


def _mostrar_destino(destino):
    """Presenta un destino sin modificar sus datos."""

    estado = (
        "Disponible"
        if destino.disponible
        else "Retirado"
    )

    precio = (
        f"{destino.entrada_clp:,}"
        .replace(",", ".")
    )

    print("\n" + "-" * 45)
    print(f"ID: {destino.id_destino}")
    print(f"Nombre: {destino.nombre}")
    print(f"Descripción: {destino.descripcion}")
    print(f"Ubicación: {destino.ubicacion}")
    print(f"Entrada: ${precio} CLP")
    print(f"Estado: {estado}")


def _confirmar(mensaje):
    """Solicita confirmación; Enter cancela por defecto."""

    respuesta = _leer_campo(
        mensaje,
        _validar_respuesta,
        "n",
    )

    return respuesta.lower() == "s"


def _registrar(catalogo):
    """Registra un destino después de confirmar sus datos."""

    print("\n--- REGISTRAR DESTINO ---")

    destino = _leer_destino()

    _mostrar_destino(destino)

    if not _confirmar("¿Confirmas el registro? (s/n)"):
        print(OPERACION_CANCELADA)
        return

    identificador = catalogo.registrar_destino(destino)

    print("\nDestino registrado correctamente.")
    print(f"ID asignado: {identificador}")


def _modificar(catalogo):
    """Modifica los datos de un destino existente."""

    print("\n--- MODIFICAR DESTINO ---")

    identificador = _leer_identificador()

    anterior = catalogo.obtener_destino(
        identificador
    )

    _mostrar_destino(anterior)

    print(
        "\nPresiona Enter para conservar "
        "el valor anterior."
    )

    destino = _leer_destino(anterior)

    if not _confirmar("¿Confirmas los cambios? (s/n)"):
        print(OPERACION_CANCELADA)
        return

    catalogo.modificar_destino(
        identificador,
        destino,
    )

    print("\nDestino actualizado correctamente.")


def _listar(catalogo, solo_disponibles):
    """Consulta y presenta los destinos del catálogo."""

    destinos = catalogo.listar_destinos(
        solo_disponibles=solo_disponibles
    )

    if not destinos:
        print("\nNo hay destinos para mostrar.")
        return

    for destino in destinos:
        _mostrar_destino(destino)

    print(f"\nTotal de destinos: {len(destinos)}")


def _listar_disponibles(catalogo):
    """Muestra únicamente los destinos disponibles."""

    print("\n--- DESTINOS DISPONIBLES ---")

    _listar(catalogo, True)


def _listar_todos(catalogo):
    """Muestra los destinos disponibles y retirados."""

    print("\n--- CATÁLOGO COMPLETO ---")

    _listar(catalogo, False)


def _retirar(catalogo):
    """Retira un destino sin eliminar sus registros relacionados."""

    print("\n--- RETIRAR DESTINO ---")

    identificador = _leer_identificador()

    destino = catalogo.obtener_destino(
        identificador
    )

    _mostrar_destino(destino)

    print(
        "\nEl destino dejará de estar disponible, "
        "pero conservará sus registros relacionados."
    )

    if not _confirmar("¿Confirmas el retiro? (s/n)"):
        print(OPERACION_CANCELADA)
        return

    catalogo.retirar_destino(
        identificador
    )

    print("\nDestino retirado correctamente.")


def _eliminar(catalogo):
    """Solicita la eliminación autorizada de un destino."""

    print("\n--- ELIMINAR DESTINO ---")

    identificador = _leer_identificador()

    destino = catalogo.obtener_destino(
        identificador
    )

    _mostrar_destino(destino)

    print(
        "\nLa eliminación es permanente. "
        "Solo se permite en modo local "
        "y cuando no existen referencias."
    )

    if not _confirmar("¿Confirmas la eliminación? (s/n)"):
        print(OPERACION_CANCELADA)
        return

    catalogo.eliminar_destino(
        identificador
    )

    print("\nDestino eliminado correctamente.")


def menu_destinos(catalogo):
    """Ejecuta el menú de destinos autorizados."""

    acciones = {
        "1": _registrar,
        "2": _modificar,
        "3": _listar_disponibles,
        "4": _listar_todos,
        "5": _retirar,
        "6": _eliminar,
    }

    while True:

        print("\n" + "=" * 45)
        print("          GESTIÓN DE DESTINOS")
        print("=" * 45)
        print("1. Registrar destino")
        print("2. Modificar destino")
        print("3. Listar destinos disponibles")
        print("4. Listar todos los destinos")
        print("5. Retirar destino")
        print("6. Eliminar destino")
        print("0. Volver al menú principal")
        print("-" * 45)

        opcion = input(
            "Selecciona una opción: "
        ).strip()

        if opcion == "0":
            return

        accion = acciones.get(opcion)

        if accion is None:
            mostrar_error(
                DatosInvalidos(
                    "Selecciona una opción válida."
                )
            )
            continue

        try:
            accion(catalogo)

        except FormularioCancelado:
            print("\nFormulario cancelado.")

        except (
            Almacenamiento,
            Configuracion,
            Conflicto,
            DatosInvalidos,
        ) as error:
            mostrar_error(error)
