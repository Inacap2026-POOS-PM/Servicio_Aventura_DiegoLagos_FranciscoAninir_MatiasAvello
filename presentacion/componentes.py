"""Piezas comunes de la ventana: título, tabla, aviso y manejo de errores."""
from tkinter import ttk

import customtkinter as ctk

from dominio.errores import AccesoDenegado, ErrorAgencia
from presentacion.mensajes import mensaje_error
from presentacion.tema import C

ANCHAS = {"Código", "Paquete", "Nombre", "Correo", "Motivo", "Destinos", "Punto de encuentro"}
ESTILO = "Aventura.Treeview"


def _estilo_tabla(widget):
    """La tabla de ttk no sigue el tema de customtkinter: se le copian los colores del diseño."""
    escala = ctk.ScalingTracker.get_widget_scaling(widget)
    familia = ctk.ThemeManager.theme["CTkFont"]["family"]
    estilo = ttk.Style(widget)
    estilo.theme_use("clam")  # "clam" permite pintar la cabecera.
    estilo.configure(ESTILO, background=C["superficie"], fieldbackground=C["superficie"],
                     foreground=C["texto"], borderwidth=0, relief="flat",
                     rowheight=int(34 * escala), font=(familia, int(-13 * escala)))
    estilo.configure(f"{ESTILO}.Heading", background=C["cabecera"],
                     foreground=C["cabecera_texto"], borderwidth=0, relief="flat",
                     bordercolor=C["cabecera"], lightcolor=C["cabecera"],
                     darkcolor=C["cabecera"], padding=(6, 8),
                     font=(familia, int(-12 * escala), "bold"))
    estilo.map(f"{ESTILO}.Heading", background=[("active", C["cabecera"])])
    estilo.map(ESTILO, background=[("selected", C["seleccion"])],
               foreground=[("selected", C["seleccion_texto"])])
    estilo.layout(ESTILO, [("Treeview.treearea", {"sticky": "nswe"})])


class Vista(ctk.CTkFrame):
    """Una vista solo llama a servicios. El servicio vuelve a revisar el permiso."""

    def __init__(self, padre, ventana, titulo, columnas):
        super().__init__(padre, fg_color="transparent")
        self.ventana = ventana
        ctk.CTkLabel(self, text=titulo, font=ctk.CTkFont(size=24, weight="bold"),
                     anchor="w").pack(fill="x")
        self.barra = ctk.CTkFrame(self, fg_color="transparent")
        self.barra.pack(fill="x", pady=(6, 0))
        tarjeta = ctk.CTkFrame(self, corner_radius=16, border_width=1)
        tarjeta.pack(fill="both", expand=True, pady=(10, 0))
        # El aviso se empaca primero para que nunca quede tapado por la tabla.
        self.aviso = ctk.CTkLabel(tarjeta, text="", wraplength=760, justify="left", anchor="w")
        self.aviso.pack(side="bottom", fill="x", padx=18, pady=(0, 10))
        ctk.CTkFrame(tarjeta, fg_color=C["borde"], height=1, corner_radius=0).pack(
            side="bottom", fill="x", padx=16, pady=(0, 8))
        rejilla = ctk.CTkFrame(tarjeta, fg_color="transparent")
        rejilla.pack(fill="both", expand=True, padx=14, pady=(14, 8))
        rejilla.grid_rowconfigure(0, weight=1)
        rejilla.grid_columnconfigure(0, weight=1)
        _estilo_tabla(self)
        self.tabla = ttk.Treeview(rejilla, columns=columnas, show="headings", height=8,
                                  style=ESTILO, selectmode="browse")
        for columna in columnas:
            self.tabla.heading(columna, text=columna, anchor="w")
            self.tabla.column(columna, width=190 if columna in ANCHAS else 95, anchor="w")
        self.tabla.tag_configure("par", background=C["fila_par"])
        self.tabla.grid(row=0, column=0, sticky="nsew")
        vertical = ctk.CTkScrollbar(rejilla, command=self.tabla.yview)
        vertical.grid(row=0, column=1, sticky="ns", padx=(4, 0))
        horizontal = ctk.CTkScrollbar(rejilla, orientation="horizontal",
                                      command=self.tabla.xview)
        horizontal.grid(row=1, column=0, sticky="ew", pady=(4, 0))
        self.tabla.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)

    def avisar(self, texto, error=False):
        self.aviso.configure(text=texto, text_color=C["peligro"] if error else C["texto"])

    def ejecutar(self, accion):
        """Devuelve (True, resultado) o (False, None). Nunca muestra trazas ni SQL (RNF10)."""
        try:
            return True, accion()
        except AccesoDenegado as error:
            self.avisar(mensaje_error(error), error=True)
            # Si la sesión venció, la ventana vuelve al inicio de sesión.
            self.ventana.revisar_sesion()
        except ErrorAgencia as error:
            self.avisar(mensaje_error(error), error=True)
        return False, None

    def mostrar(self, filas):
        self.tabla.delete(*self.tabla.get_children())
        for i, fila in enumerate(filas):
            self.tabla.insert("", "end", values=fila, tags=("par",) if i % 2 else ())
        self.avisar("" if filas else "No hay datos para mostrar.")

    def cargar(self, consulta, fila):
        ok, datos = self.ejecutar(consulta)
        if ok:
            self.mostrar([fila(dato) for dato in datos])
        return self

    def seleccion(self):
        elegida = self.tabla.selection()
        if not elegida:
            self.avisar("Selecciona una fila de la tabla.", error=True)
            return None
        return self.tabla.item(elegida[0], "values")
