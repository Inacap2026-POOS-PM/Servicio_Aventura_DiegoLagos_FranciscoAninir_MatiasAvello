"""Vistas del administrador: catálogo, cancelaciones totales (H11) y reportes (H12)."""
from tkinter import messagebox

import customtkinter as ctk

from aplicacion.servicio_cancelaciones import ServicioCancelaciones
from aplicacion.servicio_reportes import ServicioReportes
from presentacion.componentes import Vista
from presentacion.formulario_paquete import convertir_fecha


def vista_destinos(padre, ventana):
    vista = Vista(padre, ventana, "Destinos · catálogo completo",
                  ("ID", "Nombre", "Ubicación", "Entrada CLP", "Estado"))
    return vista.cargar(lambda: ventana.catalogo.listar_destinos(solo_disponibles=False),
                        lambda d: (d.id_destino, d.nombre, d.ubicacion, d.entrada_clp,
                                   "Disponible" if d.disponible else "Retirado"))


def vista_guias(padre, ventana):
    vista = Vista(padre, ventana, "Guías", ("ID", "Nombre", "Teléfono", "Correo", "Días"))
    return vista.cargar(ventana.catalogo.listar_guias,
                        lambda g: (g.id_guia, g.nombre, g.telefono, g.correo,
                                   ", ".join(g.dias_habilitados)))


def vista_paquetes(padre, ventana):
    vista = Vista(padre, ventana, "Paquetes", ("ID", "Nombre", "Destinos", "Estado"))
    return vista.cargar(ventana.catalogo.listar_paquetes,
                        lambda p: (p.id_paquete, p.nombre,
                                   ", ".join(d.nombre for d in p.destinos),
                                   "Activo" if p.activo else "Retirado"))


def vista_salidas(padre, ventana):
    vista = Vista(padre, ventana, "Salidas · historial completo",
                  ("ID", "Paquete", "Inicio", "Término", "Vendidos", "Precio CLP", "Estado"))
    return vista.cargar(ventana.catalogo.historial_salidas,
                        lambda s: (s.id_salida, s.paquete, s.inicio, s.termino,
                                   f"{s.cupos_vendidos}/{s.cupo_maximo}", s.precio_clp,
                                   s.estado))


class VistaCancelaciones(Vista):
    def __init__(self, padre, ventana):
        super().__init__(padre, ventana, "Cancelaciones totales pendientes",
                         ("ID", "Código", "Cupos", "Fecha", "Motivo"))
        self.servicio = ServicioCancelaciones(ventana.reservas.acceso, ventana.reservas.seguridad)
        for texto, aprobar in (("Aprobar y devolver", True), ("Rechazar", False)):
            ctk.CTkButton(self.barra, text=texto, width=160,
                          command=lambda a=aprobar: self.resolver(a)).pack(side="left", padx=(0, 8))
        self.refrescar()

    def refrescar(self):
        self.cargar(self.servicio.pendientes,
                    lambda c: (c["id_cancelacion"], c["codigo"], c["cantidad"], c["fecha"],
                               c["motivo"]))

    def resolver(self, aprobar):
        fila = self.seleccion()
        if fila is None:
            return
        decision = "aprobar y devolver" if aprobar else "rechazar"
        if not messagebox.askyesno("Confirmar", f"¿Confirmas {decision} la solicitud de "
                                   f"{fila[1]}?", parent=self):
            return
        ok, dato = self.ejecutar(lambda: self.servicio.resolver(fila[1], int(fila[0]), aprobar))
        if ok:
            self.refrescar()
            self.avisar(f"Devolución registrada por ${dato.monto_clp} CLP al medio {dato.medio}. "
                        f"Cupos activos: {dato.cupos_activos}." if dato is not None
                        else "Solicitud rechazada. Se mantiene la reserva.")


class VistaReportes(Vista):
    def __init__(self, padre, ventana):
        super().__init__(padre, ventana, "Reporte por período · fecha de inicio de la salida",
                         ("Salida", "Paquete", "Inicio", "Vendidos", "Devueltos", "Activos",
                          "Ocupación", "Pagos", "Devoluciones", "Neto", "Resultado"))
        self.servicio = ServicioReportes(ventana.reservas.acceso)
        self.desde = ctk.CTkEntry(self.barra, placeholder_text="Desde AAAA-MM-DD", width=150)
        self.hasta = ctk.CTkEntry(self.barra, placeholder_text="Hasta AAAA-MM-DD", width=150)
        for entrada in (self.desde, self.hasta):
            entrada.pack(side="left", padx=(0, 8))
        ctk.CTkButton(self.barra, text="Consultar", width=100, command=self.consultar).pack(
            side="left")
        self.avisar("Reporte local: solo incluye las ventas registradas en este equipo.")

    def consultar(self):
        ok, filas = self.ejecutar(lambda: self.servicio.por_periodo(
            convertir_fecha(self.desde.get().strip()), convertir_fecha(self.hasta.get().strip())))
        if not ok:
            return
        self.mostrar([(f["id_salida"], f["nombre"], f["inicio"], f["vendidos"], f["devueltos"],
                       f"{f['activos']}/{f['cupo_maximo']}", f"{f['ocupacion']:.2f} %",
                       f["pagos"], f["devoluciones"], f["neto"], f["resultado"]) for f in filas])
        if filas:
            self.avisar(f"Total neto ${sum(f['neto'] for f in filas)} CLP · Resultado estimado "
                        f"${sum(f['resultado'] for f in filas)} CLP")
