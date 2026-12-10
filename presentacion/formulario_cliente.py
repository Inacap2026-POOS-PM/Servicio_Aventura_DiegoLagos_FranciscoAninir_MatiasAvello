from aplicacion.servicio_clientes import ClienteYaRegistrado
from dominio.cliente import Cliente
from dominio.errores import Almacenamiento, Configuracion, Conflicto, DatosInvalidos

AVISO_CLIENTE = "No se pudo completar la operación. Inténtalo nuevamente."
SOLICITAR_RUT = "RUT con guion (ej. 12.345.678-5): "


def gestionar_clientes(opcion, servicio):
    try:
        if opcion == "1":
            cliente = Cliente(
                nombre=input("Nombre: "),
                apellido=input("Apellido: "),
                rut=input(SOLICITAR_RUT),
                telefono=input("Teléfono: "),
                correo=input("Correo (debe terminar en @gmail.com, ej. ejemplo@gmail.com): "),
            )
            servicio.registrar(cliente)
            print("Cliente registrado.")
        elif opcion == "2":
            cliente = servicio.buscar_por_rut(input(SOLICITAR_RUT))
            if cliente is None:
                print("No se encontró un cliente con ese RUT.")
                return
            print(f"{cliente.nombre} {cliente.apellido}")
            print(f"Teléfono: {cliente.telefono}")
            print(f"Correo: {cliente.correo}")
        else:
            print("Selecciona una de las opciones del menú.")
    except ClienteYaRegistrado:
        print("El cliente ya está registrado. Puedes consultarlo por RUT.")
    except (DatosInvalidos, Almacenamiento, Configuracion, Conflicto):
        print(AVISO_CLIENTE)