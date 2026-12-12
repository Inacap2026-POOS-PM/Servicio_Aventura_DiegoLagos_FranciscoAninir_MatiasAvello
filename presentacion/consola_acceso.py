
"""Menús de acceso y gestión de usuarios de Servicio Aventura."""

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
from presentacion.entrada_segura import leer_contrasena as getpass
from presentacion.formulario_cliente import gestionar_clientes
from presentacion.formulario_reserva import registrar_reserva
from presentacion.mensajes import mostrar_error
from presentacion.validaciones_formulario import leer_validado


REINTENTAR = "Por favor, inténtalo nuevamente.\n"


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
    """Solicita una contraseña válida y verifica su confirmación."""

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
    """Solicita una confirmación válida antes de desactivar."""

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
        estado = "activa" if usuario.activo else "desactivada"
        print(f"{usuario.id_usuario} · {usuario.nombre_usuario} · {usuario.rol.value} · {estado}")


def _crear_usuario(usuarios):
    print("\n--- CREAR USUARIO ---")
    datos = leer_cuenta()
    rol = leer_rol()
    clave = leer_clave()
    usuarios.crear_usuario(datos, rol, clave)
    print("\nCuenta creada correctamente.")


def _modificar_usuario(usuarios):
    print("\n--- MODIFICAR USUARIO ---")
    while True:
        identificador = leer_id()
        try:
            anteriores, rol = usuarios.datos_edicion(identificador)
            break
        except DatosInvalidos as error:
            mostrar_error(error)
            print(REINTENTAR)
    datos = leer_cuenta(anteriores)
    nuevo_rol = leer_rol(rol)
    clave_nueva = leer_clave(opcional=True)
    usuarios.modificar(identificador, datos, nuevo_rol, clave_nueva)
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
    """Gestiona operaciones de cuentas sin alterar los permisos del servicio."""
    acciones = {"1": _listar_usuarios, "2": _crear_usuario,
                "3": _modificar_usuario, "4": _desactivar_usuario}
    accion = acciones.get(opcion)
    if accion is None:
        raise DatosInvalidos("Selecciona una de las opciones del menú.")
    accion(usuarios)


def _mostrar_inicio():
    print("\n" + "=" * 45)
    print("             SERVICIO AVENTURA")
    print("=" * 45)
    print("1. Iniciar sesión")
    print("0. Salir")
    print("-" * 45)


def _mostrar_menu(actual, clientes, reservas):
    print("\n" + "=" * 45)
    print("             SERVICIO AVENTURA")
    print("=" * 45)
    print(f"Usuario: {actual.nombre_usuario}")
    print(f"Rol: {actual.rol.value.capitalize()}")
    print("-" * 45)
    if actual.puede_administrar_cuentas():
        print("1. Listar usuarios")
        print("2. Crear usuario")
        print("3. Modificar usuario")
        print("4. Desactivar usuario")
    elif actual.rol is Rol.VENDEDOR and clientes is not None:
        print("1. Registrar cliente")
        print("2. Buscar cliente")
        if reservas is not None:
            print("3. Confirmar reserva")
            if hasattr(reservas, "listar_solicitudes"):
                print("4. Estado de solicitudes")
    print("0. Cerrar sesión")
    print("-" * 45)


def _mostrar_solicitudes(reservas):
    try:
        print("\n--- ESTADO DE SOLICITUDES ---")
        etiquetas = {
            "pendiente": "Pendiente de confirmación",
            "confirmada": "Reserva confirmada; pago registrado",
            "requiere_revision": "No confirmada; revisar cupos, precio o permisos",
        }
        solicitudes = reservas.listar_solicitudes()
        if not solicitudes:
            print("No tienes solicitudes registradas.")
        for fila in solicitudes:
            estado_reserva = etiquetas.get(fila["estado"], "Estado no disponible")
            print(f"{fila['codigo']} · {estado_reserva}")
        avisos = {
            "requiere_vinculacion": "El responsable debe volver a vincular Supabase.",
            "sin_vincular": "El responsable debe vincular Supabase.",
            "revisar_configuracion": "El responsable debe revisar la sincronización.",
            "pendiente": "La sincronización está pendiente. Se reintentará automáticamente.",
            "al_dia": "Último envío completado.",
            "listo": "Sincronización preparada.",
        }
        estado, detalle = reservas.sincronizador.estado_detallado
        print(avisos.get(estado, "Estado de sincronización no disponible."))
        if detalle:
            print(f"Motivo: {detalle}")
    except (Almacenamiento, Configuracion, Conflicto, DatosInvalidos) as error:
        mostrar_error(error)


def _gestionar_vendedor(opcion, clientes, reservas):
    if opcion == "3" and reservas is not None:
        registrar_reserva(clientes, reservas)
    elif opcion == "4" and hasattr(reservas, "listar_solicitudes"):
        _mostrar_solicitudes(reservas)
    else:
        gestionar_clientes(opcion, clientes)


def _ejecutar_opcion(actual, opcion, usuarios, clientes, reservas):
    if actual.puede_administrar_cuentas():
        try:
            gestionar(opcion, usuarios)
        except (AccesoDenegado, Almacenamiento, Configuracion, Conflicto, DatosInvalidos) as error:
            mostrar_error(error)
        return True
    if actual.rol is Rol.VENDEDOR and clientes is not None:
        try:
            _gestionar_vendedor(opcion, clientes, reservas)
        except AccesoDenegado as error:
            mostrar_error(error)
            return False
        return True
    mostrar_error(DatosInvalidos("Selecciona 0 para cerrar la sesión."))
    return True


def _ejecutar_sesion(acceso, actual, usuarios, clientes, reservas):
    while True:
        _mostrar_menu(actual, clientes, reservas)
        opcion = input("Seleccione una opción: ").strip()
        if opcion == "0":
            print("\nSesión cerrada.")
            return
        try:
            actual = acceso.actual()
        except (AccesoDenegado, Almacenamiento) as error:
            mostrar_error(error)
            return
        if not _ejecutar_opcion(actual, opcion, usuarios, clientes, reservas):
            return


def ejecutar(acceso, usuarios, clientes=None, reservas=None):
    """Ejecuta la consola y garantiza el cierre de la sesión."""
    while True:
        _mostrar_inicio()
        opcion = input("Seleccione una opción: ").strip()
        if opcion == "0":
            return
        if opcion != "1":
            mostrar_error(DatosInvalidos("Selecciona 1 para iniciar sesión o 0 para salir."))
            print(REINTENTAR.rstrip("\n"))
            continue
        try:
            actual = acceso.iniciar_sesion(input("Usuario: "), getpass("Contraseña: "))
            print(f"\nSesión iniciada · {actual.nombre_usuario} · {actual.rol.value}")
            _ejecutar_sesion(acceso, actual, usuarios, clientes, reservas)
        except (AccesoDenegado, Almacenamiento, Configuracion, Conflicto, DatosInvalidos) as error:
            mostrar_error(error)
        finally:
            acceso.cerrar_sesion()
