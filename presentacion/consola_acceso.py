from presentacion.entrada_segura import leer_contrasena as getpass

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
        print("\n" + "=" * 45)
        print("             SERVICIO AVENTURA")
        print("=" * 45)
        print("1. Iniciar sesión")
        print("0. Salir")
        print("-" * 45)

        opcion = input("Seleccione una opción: ").strip()
        if opcion == "0":
            return
        if opcion != "1":
            print("Selecciona 1 o 0.")
            continue
        try:
            actual = acceso.iniciar_sesion(input("Usuario: "), getpass("Contraseña: "))
            print(f"Sesión iniciada · {actual.nombre_usuario} · {actual.rol.value}")
            while True:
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

                opcion = input("Seleccione una opción: ").strip()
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
                        elif opcion == "4" and hasattr(reservas, "listar_solicitudes"):
                            try:
                                etiquetas = {"pendiente": "Pendiente de confirmación",
                                    "confirmada": "Reserva confirmada; pago registrado",
                                    "requiere_revision": "No confirmada; revisar cupos, precio o permisos"}
                                for fila in reservas.listar_solicitudes():
                                    print(f"{fila['codigo']} · {etiquetas[fila['estado']]}")
                                avisos = {"requiere_vinculacion": "El responsable debe volver a vincular Supabase.",
                                    "sin_vincular": "El responsable debe vincular Supabase.",
                                    "revisar_configuracion": "El responsable debe revisar la sincronización.",
                                    "pendiente": "Hay envíos pendientes. Se reintentarán automáticamente.",
                                    "al_dia": "Último envío completado.", "listo": "Sincronización preparada."}
                                print(avisos[reservas.sincronizador.estado])
                            except (Almacenamiento, Configuracion, Conflicto, DatosInvalidos):
                                print(AVISO_CLIENTE)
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