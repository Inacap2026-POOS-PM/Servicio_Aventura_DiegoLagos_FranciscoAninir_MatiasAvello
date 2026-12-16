"""Piezas comunes de la ventana: título, tabla, aviso y manejo de errores."""
from tkinter import ttk

import customtkinter as ctk

from dominio.errores import AccesoDenegado, ErrorAgencia
from presentacion.mensajes import mensaje_error

ANCHAS = {"Código", "Paquete", "Nombre", "Correo", "Motivo", "Destinos", "Punto de encuentro"}


def _estilo_tabla(widget):
    """La tabla de ttk no sigue el tema de customtkinter: se le copian sus colores."""
    oscuro = ctk.get_appearance_mode() == "Dark"
    tema = ctk.ThemeManager.theme
    fondo = tema["CTkFrame"]["fg_color"][oscuro]
    texto = tema["CTkLabel"]["text_color"][oscuro]
    estilo = ttk.Style(widget)
    estilo.theme_use("default")
    estilo.configure("Treeview", background=fondo, fieldbackground=fondo, foreground=texto,
                     rowheight=26, borderwidth=0)
    estilo.configure("Treeview.Heading", background=tema["CTkButton"]["fg_color"][oscuro],
                     foreground="white", relief="flat")
    estilo.map("Treeview", background=[("selected", tema["CTkButton"]["hover_color"][oscuro])])


class Vista(ctk.CTkFrame):
    """Una vista solo llama a servicios. El servicio vuelve a revisar el permiso."""

    def __init__(self, padre, ventana, titulo, columnas):
        super().__init__(padre)
        self.ventana = ventana
        ctk.CTkLabel(self, text=titulo, font=ctk.CTkFont(size=18, weight="bold")).pack(
            anchor="w", padx=12, pady=(12, 4))
        self.barra = ctk.CTkFrame(self, fg_color="transparent")
        self.barra.pack(fill="x", padx=12)
        _estilo_tabla(self)
        self.tabla = ttk.Treeview(self, columns=columnas, show="headings", height=14)
        for columna in columnas:
            self.tabla.heading(columna, text=columna)
            self.tabla.column(columna, width=190 if columna in ANCHAS else 95, anchor="w")
        self.tabla.pack(fill="both", expand=True, padx=12, pady=(8, 0))
        desplazar = ctk.CTkScrollbar(self, orientation="horizontal", command=self.tabla.xview)
        self.tabla.configure(xscrollcommand=desplazar.set)
        desplazar.pack(fill="x", padx=12, pady=(0, 8))
        self.aviso = ctk.CTkLabel(self, text="", wraplength=700, justify="left")
        self.aviso.pack(anchor="w", padx=12, pady=(0, 12))

    def avisar(self, texto):
        self.aviso.configure(text=texto)

    def ejecutar(self, accion):
        """Devuelve (True, resultado) o (False, None). Nunca muestra trazas ni SQL (RNF10)."""
        try:
            return True, accion()
        except AccesoDenegado as error:
            self.avisar(mensaje_error(error))
            # Si la sesión venció, la ventana vuelve al inicio de sesión.
            self.ventana.revisar_sesion()
        except ErrorAgencia as error:
            self.avisar(mensaje_error(error))
        return False, None

    def mostrar(self, filas):
        self.tabla.delete(*self.tabla.get_children())
        for fila in filas:
            self.tabla.insert("", "end", values=fila)
        self.avisar("" if filas else "No hay datos para mostrar.")

    def cargar(self, consulta, fila):
        ok, datos = self.ejecutar(consulta)
        if ok:
            self.mostrar([fila(dato) for dato in datos])
        return self

    def seleccion(self):
        elegida = self.tabla.selection()
        if not elegida:
            self.avisar("Selecciona una fila de la tabla.")
            return None
        return self.tabla.item(elegida[0], "values")
