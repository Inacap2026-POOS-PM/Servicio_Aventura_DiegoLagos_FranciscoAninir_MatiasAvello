from getpass import getpass

from dominio.errores import AccesoDenegado, Almacenamiento, Configuracion, Conflicto, DatosInvalidos
from dominio.usuario import DatosCuenta, Rol
from presentacion.formulario_cliente import AVISO_CLIENTE, gestionar_clientes


def leer_cuenta(anterior=None):
    def campo(etiqueta, valor=""):
        nuevo = input(f"{etiqueta} [{valor}]: " if valor else f"{etiqueta}: ").strip()
        return nuevo or valor

    return DatosCuenta(
        campo("Usuario", anterior.nombre_usuario if anterior else ""),
        campo("Nombre completo", anterior.nombre if anterior else ""),
        campo("Teléfono", anterior.telefono if anterior else ""),
        campo("Correo", anterior.correo if anterior else ""),
    )


def leer_rol(actual=None):
    opciones = {"1": Rol.VENDEDOR, "2": Rol.ADMINISTRADOR}
    eleccion = input("Rol: 1 Vendedor / 2 Administrador" +
                     (f" [Enter conserva {actual.value}]: " if actual else ": ")).strip()
    if actual and not eleccion:
        return actual
    if eleccion not in opciones:
        raise DatosInvalidos("Elige 1 para vendedor o 2 para administrador.")
    return opciones[eleccion]


def leer_clave(opcional=False):
    clave = getpass("Nueva contraseña (Enter conserva la actual): " if opcional else "Nueva contraseña: ")
    if not clave and opcional:
        return None
    if clave != getpass("Repite la contraseña: "):
        raise DatosInvalidos("Las contraseñas ingresadas no coinciden.")
    return clave


def leer_id():
    try:
        return int(input("ID de la cuenta: ").strip())
    except ValueError as exc:
        raise DatosInvalidos("Ingresa el número de la cuenta.") from exc


def alta_inicial(usuarios):
    print("Configuración inicial de Viajes Aventura · Superadministrador")
    while True:
        try:
            usuarios.crear_superadministrador(leer_cuenta(), leer_clave())
            print("Cuenta inicial creada. Ya puedes iniciar sesión.")
            return
        except DatosInvalidos as exc:
            print(exc)


def gestionar(opcion, usuarios):
    if opcion == "1":
        for u in usuarios.listar():
            estado = "activa" if u.activo else "desactivada"
            print(f"{u.id_usuario} · {u.nombre_usuario} · {u.rol.value} · {estado}")
    elif opcion == "2":
        usuarios.crear_usuario(leer_cuenta(), leer_rol(), leer_clave())
        print("Cuenta creada.")
    elif opcion == "3":
        identificador = leer_id()
        anteriores, rol = usuarios.datos_edicion(identificador)
        usuarios.modificar(identificador, leer_cuenta(anteriores), leer_rol(rol), leer_clave(opcional=True))
        print("Cuenta actualizada.")
    elif opcion == "4":
        identificador = leer_id()
        if input("¿Confirmas la desactivación? [s/N]: ").strip().lower() == "s":
            usuarios.desactivar(identificador)
            print("Cuenta desactivada.")
    else:
        raise DatosInvalidos("Selecciona una de las opciones del menú.")


def ejecutar(acceso, usuarios, clientes=None, reservas=None):
    from presentacion.formulario_reserva import registrar_reserva
    while True:
        opcion = input("\nViajes Aventura · 1 Iniciar sesión / 0 Salir: ").strip()
        if opcion == "0":
            return
        if opcion != "1":
            print("Selecciona 1 o 0.")
            continue
        try:
            actual = acceso.iniciar_sesion(input("Usuario: "), getpass("Contraseña: "))
            print(f"Sesión iniciada · {actual.nombre_usuario} · {actual.rol.value}")
            while True:
                menu = "1 Listar / 2 Crear / 3 Modificar / 4 Desactivar / " if actual.puede_administrar_cuentas() else ""
                if actual.rol is Rol.VENDEDOR and clientes is not None:
                    menu = "1 Registrar cliente / 2 Buscar cliente / "
                    if reservas is not None:
                        menu += "3 Confirmar reserva / "
                opcion = input(menu + "0 Cerrar sesión: ").strip()
                if opcion == "0":
                    print("Sesión cerrada.")
                    break
                try:
                    actual = acceso.actual()
                except (AccesoDenegado, Almacenamiento):
                    print(AVISO_CLIENTE)
                    break
                if actual.puede_administrar_cuentas():
                    try:
                        gestionar(opcion, usuarios)
                    except (AccesoDenegado, Almacenamiento, Configuracion, Conflicto, DatosInvalidos) as exc:
                        print(exc)
                elif actual.rol is Rol.VENDEDOR and clientes is not None:
                    try:
                        if opcion == "3" and reservas is not None:
                            registrar_reserva(clientes, reservas)
                        else:
                            gestionar_clientes(opcion, clientes)
                    except AccesoDenegado:
                        print(AVISO_CLIENTE)
                        break
                else:
                    print("Selecciona 0 para cerrar la sesión.")
        except (AccesoDenegado, Almacenamiento, Configuracion, Conflicto) as exc:
            print(exc)
        finally:
            acceso.cerrar_sesion()