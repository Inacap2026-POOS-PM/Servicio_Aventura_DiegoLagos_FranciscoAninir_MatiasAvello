"""Administración de guías desde la consola."""

from dominio.datos_contacto import normalizar_correo, normalizar_nombre, normalizar_telefono
from dominio.errores import Almacenamiento, Configuracion, Conflicto, DatosInvalidos
from dominio.guia import DIAS_SEMANA, Guia, normalizar_dias_habilitados
from presentacion.mensajes import etiqueta_persona, mostrar_error
from presentacion.validaciones_formulario import FormularioCancelado, leer_validado


def leer_dias(texto):
    numeros = [parte.strip() for parte in texto.split(",")]
    if any(n not in ("1", "2", "3", "4", "5", "6", "7") for n in numeros):
        raise DatosInvalidos("Usa números del 1 al 7 separados por comas.")
    return normalizar_dias_habilitados([DIAS_SEMANA[int(n)-1] for n in numeros])


def registrar_guia(catalogo):
    nombre = leer_validado("Nombre: ", normalizar_nombre, cancelable=True)
    telefono = leer_validado("Teléfono: ", normalizar_telefono, cancelable=True)
    correo = leer_validado("Correo: ", normalizar_correo, cancelable=True)
    print(" · ".join(f"{i} {dia}" for i, dia in enumerate(DIAS_SEMANA, 1)))
    dias = leer_validado("Días (ej. 1,3,5): ", leer_dias, cancelable=True)
    guia = Guia(nombre, telefono, correo, leer_dias(dias))
    identificador = catalogo.registrar_guia(guia)
    print(f"{etiqueta_persona(guia)} registrado correctamente. ID {identificador}")


def menu_guias(catalogo):
    while True:
        print("\n1. Registrar guía\n2. Listar guías\n0. Volver")
        opcion = input("Opción: ").strip()
        try:
            if opcion == "0":
                return
            if opcion == "1":
                registrar_guia(catalogo)
            elif opcion == "2":
                guias = catalogo.listar_guias()
                if not guias:
                    print("No hay guías registrados.")
                for guia in guias:
                    print(f"{guia.id_guia} · {guia.nombre} · {guia.telefono} · "
                          f"{guia.correo} · {', '.join(guia.dias_habilitados)}")
            else:
                raise DatosInvalidos("Selecciona una opción del menú.")
        except FormularioCancelado:
            print("Registro cancelado.")
        except (Almacenamiento, Configuracion, Conflicto, DatosInvalidos) as error:
            mostrar_error(error)