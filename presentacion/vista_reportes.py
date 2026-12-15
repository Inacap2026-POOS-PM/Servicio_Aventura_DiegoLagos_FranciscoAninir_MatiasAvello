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
        print(f"Pagos ${f['pagos']} · Devoluciones ${f['devoluciones']} · "
              f"Ingreso neto ${f['neto']} · Resultado estimado ${f['resultado']} CLP")
    print(f"Total neto ${sum(f['neto'] for f in filas)} CLP · "
          f"Resultado estimado ${sum(f['resultado'] for f in filas)} CLP")