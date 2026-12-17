"""Consultas de reservas con filtros opcionales."""
from presentacion.mensajes import clp
from dominio.cliente import normalizar_rut
from dominio.errores import DatosInvalidos
from dominio.pago import validar_entero_positivo
from dominio.reserva import normalizar_codigo
from presentacion.formulario_paquete import campo


def _busqueda(texto):
    if texto.upper().startswith("VA-"):
        return normalizar_codigo(texto)
    return normalizar_rut(texto)


def _filtro(texto):
    if not texto:
        return None
    if not texto.isascii() or not texto.isdigit() or len(texto) > 19:
        raise DatosInvalidos("Ingresa el ID o deja el campo vacío.")
    validar_entero_positivo(int(texto))
    return int(texto)


def historial(reservas):
    clave = campo("RUT del cliente o código de reserva: ", _busqueda)
    vendedor = _filtro(campo("ID vendedor (Enter para todos): ", _filtro))
    paquete = _filtro(campo("ID paquete (Enter para todos): ", _filtro))
    filas = reservas.buscar(clave, vendedor, paquete)
    if not filas:
        print("No se encontraron reservas.")
    for f in filas:
        print(f"{f['codigo']} · Compra {f['fecha']} · {f['estado']}")
        print(f"Paquete {f['id_paquete']} {f['paquete']} · Salida {f['id_salida']} "
              f"del {f['inicio']} al {f['termino']} · Vendedor {f['id_vendedor']} {f['vendedor']}")
        print(f"Comprados {f['cantidad_inicial']} · Devueltos {f['devueltos']} · Activos {f['activos']}")
        print(f"Pago original {clp(f['monto_clp'])} · {f['medio']}")
        if f["pendiente"]:
            print("Cancelación pendiente de aprobación.")
        if f["observaciones"]:
            print("Observaciones:", " ".join(f["observaciones"].split()))
