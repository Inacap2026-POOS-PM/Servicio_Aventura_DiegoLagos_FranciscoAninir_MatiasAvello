from presentacion.mensajes import clp
from presentacion.formulario_paquete import fecha


def mostrar_reporte(servicio):
    print("Reporte local por inicio de salida. Solo incluye ventas registradas en este equipo.")
    filas = servicio.por_periodo(fecha("Desde"), fecha("Hasta"))
    if not filas:
        print("No hay salidas en este período.")
        return
    for f in filas:
        print(f"{f['id_salida']} · {f['nombre']} · {f['inicio']} · Vendidos {f['vendidos']} "
              f"· Devueltos {f['devueltos']} · Activos {f['activos']}/{f['cupo_maximo']} "
              f"· Ocupación {f['ocupacion']:.2f}%")
        print(f"Pagos {clp(f['pagos'])} · Devoluciones {clp(f['devoluciones'])} · "
              f"Ingreso neto {clp(f['neto'])} · Resultado estimado {clp(f['resultado'])}")
    print(f"Total neto {clp(sum(f['neto'] for f in filas))} · "
          f"Resultado estimado {clp(sum(f['resultado'] for f in filas))}")
