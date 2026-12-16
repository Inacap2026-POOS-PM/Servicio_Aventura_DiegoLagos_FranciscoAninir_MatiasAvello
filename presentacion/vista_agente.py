"""Vistas del vendedor: salidas que se pueden vender (H08) y búsqueda de reservas (H10)."""
import customtkinter as ctk

from presentacion.componentes import Vista


def vista_salidas_disponibles(padre, ventana):
    vista = Vista(padre, ventana, "Salidas disponibles para vender",
                  ("ID", "Paquete", "Inicio", "Término", "Punto de encuentro",
                   "Cupos libres", "Precio CLP"))
    return vista.cargar(ventana.catalogo.listar_salidas_vigentes,
                        lambda s: (s.id_salida, s.paquete, s.inicio, s.termino, s.lugar,
                                   s.cupos_disponibles(), s.precio_clp))


class VistaBuscarReserva(Vista):
    def __init__(self, padre, ventana):
        super().__init__(padre, ventana, "Buscar reserva e historial",
                         ("Código", "Compra", "Estado", "Paquete", "Inicio",
                          "Activos", "Devueltos", "Pago CLP", "Cancelación"))
        self.valor = ctk.CTkEntry(self.barra, width=280,
                                  placeholder_text="RUT del cliente o código VA-…")
        self.valor.pack(side="left")
        self.valor.bind("<Return>", lambda _evento: self.buscar())
        ctk.CTkButton(self.barra, text="Buscar", width=90, command=self.buscar).pack(
            side="left", padx=8)
        self.avisar("El RUT se puede escribir con o sin puntos. Se busca por su índice, "
                    "nunca en texto plano.")

    def buscar(self):
        ok, filas = self.ejecutar(lambda: self.ventana.reservas.buscar(self.valor.get()))
        if ok:
            self.mostrar([(f["codigo"], f["fecha"], f["estado"], f["paquete"], f["inicio"],
                           f["activos"], f["devueltos"], f["monto_clp"],
                           "Total pendiente" if f["pendiente"] else "") for f in filas])
