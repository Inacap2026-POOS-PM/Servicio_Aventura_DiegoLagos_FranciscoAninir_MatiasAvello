
"""Menús de acceso y gestión de Servicio Aventura."""

from aplicacion.servicio_cancelaciones import ServicioCancelaciones
from aplicacion.servicio_reportes import ServicioReportes
from presentacion.formulario_paquete import filtrar_salidas, menu_paquetes, mostrar_salidas
from presentacion.vista_cancelaciones import gestionar_reserva, resolver_solicitudes
from presentacion.vista_reportes import mostrar_reporte
from presentacion.vista_reservas import historial
from presentacion.validaciones_formulario import FormularioCancelado
from dominio.datos_contacto import (
    normalizar_nombre,
    normalizar_telefono,
    normalizar_correo,
)

from dominio.errores import (
    AccesoDenegado,
    Almacenamiento,
    Configuracion,
    Conflicto,
    DatosInvalidos,
)

from dominio.usuario import (
    DatosCuenta,
    Rol,
    normalizar_usuario,
    validar_contrasena,
)

from presentacion.entrada_segura import (
    leer_contrasena as getpass,
)

from presentacion.formulario_cliente import gestionar_clientes
from presentacion.formulario_destino import menu_destinos
from presentacion.formulario_guia import menu_guias
from presentacion.formulario_reserva import registrar_reserva
from presentacion.mensajes import etiqueta_persona, mostrar_error
from presentacion.validaciones_formulario import leer_validado


REINTENTAR = "Por favor, inténtalo nuevamente.\n"

ROLES_CATALOGO = frozenset({
    Rol.ADMINISTRADOR,
    Rol.SUPERADMINISTRADOR,
})


def leer_cuenta(anterior=None):
    """Solicita y valida individualmente los datos de una cuenta."""

    def campo(etiqueta, validador, valor=None):
        mensaje = (
            f"{etiqueta} [{valor}]: "
            if valor is not None
            else f"{etiqueta}: "
        )

        return leer_validado(
            mensaje,
            validador,
            valor_anterior=valor,
        )

    return DatosCuenta(
        campo(
            "Usuario",
            normalizar_usuario,
            anterior.nombre_usuario if anterior else None,
        ),
        campo(
            "Nombre completo",
            normalizar_nombre,
            anterior.nombre if anterior else None,
        ),
        campo(
            "Teléfono",
            normalizar_telefono,
            anterior.telefono if anterior else None,
        ),
        campo(
            "Correo",
            normalizar_correo,
            anterior.correo if anterior else None,
        ),
    )


def leer_rol(actual=None):
    """Solicita un rol permitido hasta recibir una opción válida."""

    opciones = {
        "1": Rol.VENDEDOR,
        "2": Rol.ADMINISTRADOR,
    }

    while True:
        mensaje = "Rol: 1 Vendedor / 2 Administrador"

        if actual is not None:
            mensaje += f" [Enter conserva {actual.value}]"

        eleccion = input(mensaje + ": ").strip()

        if actual is not None and not eleccion:
            return actual

        if eleccion in opciones:
            return opciones[eleccion]

        mostrar_error(
            DatosInvalidos(
                "Selecciona 1 para vendedor o 2 para administrador."
            )
        )

        print(REINTENTAR)


def leer_clave(opcional=False):
    """Solicita una contraseña válida y su confirmación."""

    while True:
        mensaje = (
            "Nueva contraseña (Enter conserva la actual): "
            if opcional
            else "Nueva contraseña: "
        )

        clave = getpass(mensaje)

        if opcional and not clave:
            return None

        try:
            validar_contrasena(clave)
            break

        except DatosInvalidos as error:
            mostrar_error(error)
            print(REINTENTAR)

    while True:
        confirmacion = getpass("Repite la contraseña: ")

        if clave == confirmacion:
            return clave

        mostrar_error(
            DatosInvalidos(
                "Las contraseñas ingresadas no coinciden."
            )
        )

        print(REINTENTAR)


def leer_id():
    """Solicita un identificador de cuenta válido."""

    while True:
        texto = input("ID de la cuenta: ").strip()

        if (
            texto.isascii()
            and texto.isdigit()
            and len(texto) <= 19
        ):
            identificador = int(texto)

            if 1 <= identificador <= 2**63 - 1:
                return identificador

        mostrar_error(
            DatosInvalidos(
                "Ingresa un identificador de cuenta válido."
            )
        )

        print(REINTENTAR)


def confirmar_desactivacion():
    """Solicita confirmación antes de desactivar una cuenta."""

    while True:
        respuesta = input(
            "¿Confirmas la desactivación? [s/N]: "
        ).strip().lower()

        if respuesta == "s":
            return True

        if respuesta in {"n", ""}:
            return False

        mostrar_error(
            DatosInvalidos(
                "Ingresa s para confirmar o n para cancelar."
            )
        )

        print(REINTENTAR)


def alta_inicial(usuarios):
    """Permite crear la cuenta inicial del superadministrador."""

    print("\nConfiguración inicial de Servicio Aventura")
    print("Creación del superadministrador")

    while True:
        try:
            usuarios.crear_superadministrador(
                leer_cuenta(),
                leer_clave(),
            )

            print(
                "\nCuenta inicial creada. "
                "Ya puedes iniciar sesión."
            )

            return

        except DatosInvalidos as error:
            mostrar_error(error)


def _listar_usuarios(usuarios):
    print("\n--- LISTADO DE USUARIOS ---")

    for usuario in usuarios.listar():
        estado = (
            "activa"
            if usuario.activo
            else "desactivada"
        )

        print(
            f"{usuario.id_usuario} · "
            f"{usuario.nombre_usuario} · "
            f"{usuario.rol.value} · {estado}"
        )


def _crear_usuario(usuarios):
    print("\n--- CREAR USUARIO ---")

    datos = leer_cuenta()
    rol = leer_rol()
    clave = leer_clave()

    usuarios.crear_usuario(
        datos,
        rol,
        clave,
    )

    print("\nCuenta creada correctamente.")


def _modificar_usuario(usuarios):
    print("\n--- MODIFICAR USUARIO ---")

    while True:
        identificador = leer_id()

        try:
            anteriores, rol = usuarios.datos_edicion(
                identificador
            )
            break

        except DatosInvalidos as error:
            mostrar_error(error)
            print(REINTENTAR)

    datos = leer_cuenta(anteriores)
    nuevo_rol = leer_rol(rol)
    clave_nueva = leer_clave(opcional=True)

    usuarios.modificar(
        identificador,
        datos,
        nuevo_rol,
        clave_nueva,
    )

    print("\nCuenta actualizada correctamente.")


def _desactivar_usuario(usuarios):
    print("\n--- DESACTIVAR USUARIO ---")

    identificador = leer_id()

    if confirmar_desactivacion():
        usuarios.desactivar(identificador)
        print("\nCuenta desactivada correctamente.")

    else:
        print("\nOperación cancelada.")


def gestionar(opcion, usuarios):
    """Gestiona operaciones de cuentas."""

    acciones = {
        "1": _listar_usuarios,
        "2": _crear_usuario,
        "3": _modificar_usuario,
        "4": _desactivar_usuario,
    }

    accion = acciones.get(opcion)

    if accion is None:
        raise DatosInvalidos(
            "Selecciona una de las opciones del menú."
        )

    accion(usuarios)


def _mostrar_inicio():
    print("\n" + "=" * 45)
    print("             SERVICIO AVENTURA")
    print("=" * 45)
    print("1. Iniciar sesión")
    print("0. Salir")
    print("-" * 45)


def _puede_gestionar_catalogo(actual, catalogo):
    return (
        catalogo is not None
        and actual.activo
        and actual.rol in ROLES_CATALOGO
    )


def _mostrar_menu_superadministrador(catalogo):
    print("1. Listar usuarios")
    print("2. Crear usuario")
    print("3. Modificar usuario")
    print("4. Desactivar usuario")

    if catalogo is not None:
        print("5. Gestionar destinos")
        print("6. Gestionar guías")


def _mostrar_menu_vendedor(reservas):
    print("1. Registrar cliente")
    print("2. Buscar cliente")

    if reservas is not None:
        print("3. Confirmar reserva")

        if hasattr(reservas, "listar_solicitudes"):
            print("4. Estado de solicitudes")


def _mostrar_menu(
    actual,
    clientes,
    reservas,
    catalogo=None,
):
    print("\n" + "=" * 45)
    print("             SERVICIO AVENTURA")
    print("=" * 45)

    print(f"{etiqueta_persona(actual)}: {actual.nombre_usuario}")
    print(f"Rol: {actual.rol.value.capitalize()}")

    print("-" * 45)

    if actual.puede_administrar_cuentas():
        _mostrar_menu_superadministrador(catalogo)

    elif _puede_gestionar_catalogo(
        actual,
        catalogo,
    ):
        print("1. Gestionar destinos")
        print("2. Gestionar guías")

    elif (
        actual.rol is Rol.VENDEDOR
        and clientes is not None
    ):
        _mostrar_menu_vendedor(reservas)

    if reservas is not None:
        local = not hasattr(reservas, "sincronizador")
        if actual.rol is Rol.VENDEDOR:
            if catalogo is not None:
                print("5. Ver salidas disponibles")
            print("6. Buscar reserva e historial")
            if local:
                print("7. Modificar reserva o cancelar cupos")
            if catalogo is not None:
                print("8. Filtrar salidas por fecha y cupos")
        elif _puede_gestionar_catalogo(actual, catalogo):
            n = 7 if actual.puede_administrar_cuentas() else 3
            print(f"{n}. Paquetes y salidas")
            if local:
                print(f"{n+1}. Gestionar solicitudes de cancelación")
            print(f"{n+2}. Reporte por período")
    print("0. Cerrar sesión")
    print("-" * 45)


def _mostrar_solicitudes(reservas):
    try:
        print("\n--- ESTADO DE SOLICITUDES ---")

        etiquetas = {
            "pendiente":
                "Pendiente de confirmación",

            "confirmada":
                "Reserva confirmada; pago registrado",

            "requiere_revision":
                "No confirmada; revisar cupos, precio o permisos",
        }

        solicitudes = reservas.listar_solicitudes()

        if not solicitudes:
            print("No tienes solicitudes registradas.")

        for fila in solicitudes:
            estado_reserva = etiquetas.get(
                fila["estado"],
                "Estado no disponible",
            )

            print(
                f"{fila['codigo']} · "
                f"{estado_reserva}"
            )

        avisos = {
            "requiere_vinculacion":
                "El responsable debe volver a vincular Supabase.",

            "sin_vincular":
                "El responsable debe vincular Supabase.",

            "revisar_configuracion":
                "El responsable debe revisar la sincronización.",

            "pendiente":
                "La sincronización está pendiente. "
                "Se reintentará automáticamente.",

            "al_dia":
                "Último envío completado.",

            "listo":
                "Sincronización preparada.",
        }

        estado, detalle = (
            reservas.sincronizador.estado_detallado
        )

        print(
            avisos.get(
                estado,
                "Estado de sincronización no disponible.",
            )
        )

        if detalle:
            print(f"Motivo: {detalle}")

    except (
        Almacenamiento,
        Configuracion,
        Conflicto,
        DatosInvalidos,
    ) as error:
        mostrar_error(error)


def _gestionar_vendedor(opcion, clientes, reservas):

    if opcion == "3" and reservas is not None:
        registrar_reserva(clientes, reservas)

    elif (
        opcion == "4"
        and hasattr(reservas, "listar_solicitudes")
    ):
        _mostrar_solicitudes(reservas)

    else:
        gestionar_clientes(opcion, clientes)


def _menu_catalogo(actual, opcion, catalogo):
    if not _puede_gestionar_catalogo(actual, catalogo):
        return None
    if actual.rol is Rol.SUPERADMINISTRADOR:
        return {"5": menu_destinos, "6": menu_guias}.get(opcion)
    return {"1": menu_destinos, "2": menu_guias}.get(opcion)


def _ejecutar_cuentas(opcion, usuarios):

    try:
        gestionar(opcion, usuarios)

    except (
        AccesoDenegado,
        Almacenamiento,
        Configuracion,
        Conflicto,
        DatosInvalidos,
    ) as error:
        mostrar_error(error)


def _ejecutar_vendedor(opcion, clientes, reservas):

    try:
        _gestionar_vendedor(
            opcion,
            clientes,
            reservas,
        )

    except AccesoDenegado as error:
        mostrar_error(error)
        return False

    return True


def _operacion_agencia(actual, opcion, reservas, catalogo):
    if reservas is None:
        return False
    local = not hasattr(reservas, "sincronizador")
    if actual.rol is Rol.VENDEDOR:
        if opcion == "8" and catalogo is not None:
            filtrar_salidas(catalogo.listar_salidas_vigentes)
            return True
        if opcion in ("3", "5") and catalogo is not None:
            hay_salidas = mostrar_salidas(catalogo.listar_salidas_vigentes())
            return opcion == "5" or not hay_salidas
        if opcion == "6":
            historial(reservas)
            return True
        if opcion == "7" and local:
            gestionar_reserva(ServicioCancelaciones(reservas.acceso, reservas.seguridad))
            return True
    elif _puede_gestionar_catalogo(actual, catalogo):
        n = 7 if actual.puede_administrar_cuentas() else 3
        if opcion == str(n):
            menu_paquetes(catalogo)
            return True
        if opcion == str(n+1) and local:
            resolver_solicitudes(ServicioCancelaciones(reservas.acceso, reservas.seguridad))
            return True
        if opcion == str(n+2):
            mostrar_reporte(ServicioReportes(reservas.acceso))
            return True
    return False


def _ejecutar_opcion(
    actual,
    opcion,
    usuarios,
    clientes,
    reservas,
    catalogo=None,
):

    try:
        if _operacion_agencia(actual, opcion, reservas, catalogo):
            return True
    except FormularioCancelado:
        print("Operación cancelada.")
        return True
    except AccesoDenegado as error:
        mostrar_error(error)
        return False
    except (DatosInvalidos, Conflicto, Configuracion, Almacenamiento) as error:
        mostrar_error(error)
        return True

    menu = _menu_catalogo(actual, opcion, catalogo)
    if menu is not None:
        try:
            menu(catalogo)
        except AccesoDenegado as error:
            mostrar_error(error)
            return False
        return True

    if actual.puede_administrar_cuentas():
        _ejecutar_cuentas(opcion, usuarios)
        return True

    if (
        actual.rol is Rol.VENDEDOR
        and clientes is not None
    ):
        return _ejecutar_vendedor(
            opcion,
            clientes,
            reservas,
        )

    mostrar_error(
        DatosInvalidos(
            "Selecciona una de las opciones del menú."
        )
    )

    return True


def _ejecutar_sesion(
    acceso,
    actual,
    usuarios,
    clientes,
    reservas,
    catalogo=None,
):

    while True:

        _mostrar_menu(
            actual,
            clientes,
            reservas,
            catalogo,
        )

        opcion = input(
            "Seleccione una opción: "
        ).strip()

        if opcion == "0":
            print("\nSesión cerrada.")
            return

        try:
            actual = acceso.actual()

        except (
            AccesoDenegado,
            Almacenamiento,
        ) as error:
            mostrar_error(error)
            return

        if not _ejecutar_opcion(
            actual,
            opcion,
            usuarios,
            clientes,
            reservas,
            catalogo,
        ):
            return


def ejecutar(
    acceso,
    usuarios,
    clientes=None,
    reservas=None,
    catalogo=None,
):
    """Ejecuta la consola y garantiza el cierre de sesión."""

    while True:

        _mostrar_inicio()

        opcion = input(
            "Seleccione una opción: "
        ).strip()

        if opcion == "0":
            return

        if opcion != "1":
            mostrar_error(
                DatosInvalidos(
                    "Selecciona 1 para iniciar sesión o 0 para salir."
                )
            )

            print(REINTENTAR.rstrip("\n"))
            continue

        try:
            actual = acceso.iniciar_sesion(
                input("Usuario: "),
                getpass("Contraseña: "),
            )

            print(
                f"\nSesión iniciada · "
                f"{actual.nombre_usuario} · "
                f"{actual.rol.value}"
            )

            _ejecutar_sesion(
                acceso,
                actual,
                usuarios,
                clientes,
                reservas,
                catalogo,
            )

        except (
            AccesoDenegado,
            Almacenamiento,
            Configuracion,
            Conflicto,
            DatosInvalidos,
        ) as error:
            mostrar_error(error)

        finally:
            acceso.cerrar_sesion()
