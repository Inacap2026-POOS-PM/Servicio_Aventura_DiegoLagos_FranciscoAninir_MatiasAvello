"""Ventana principal: inicio de sesión, menú según el rol y cierre de sesión (H13, RF25)."""
import customtkinter as ctk

from dominio.errores import AccesoDenegado, Almacenamiento
from dominio.usuario import Rol
from presentacion.inicio_sesion import InicioSesion
from presentacion.mensajes import etiqueta_persona, mensaje_error
from presentacion.vista_administrador import (
    VistaCancelaciones, VistaReportes, vista_destinos, vista_guias, vista_paquetes, vista_salidas)
from presentacion.vista_agente import VistaBuscarReserva, vista_salidas_disponibles
from presentacion.vista_superadministrador import VistaCuentas

VISTAS = {
    "Cuentas": VistaCuentas,
    "Destinos": vista_destinos,
    "Guías": vista_guias,
    "Paquetes": vista_paquetes,
    "Salidas": vista_salidas,
    "Cancelaciones": VistaCancelaciones,
    "Reportes": VistaReportes,
    "Salidas disponibles": vista_salidas_disponibles,
    "Buscar reserva": VistaBuscarReserva,
}
CATALOGO = ("Destinos", "Guías", "Paquetes", "Salidas", "Cancelaciones", "Reportes")
SECCIONES = {
    Rol.SUPERADMINISTRADOR: ("Cuentas",) + CATALOGO,
    Rol.ADMINISTRADOR: CATALOGO,
    Rol.VENDEDOR: ("Salidas disponibles", "Buscar reserva"),
}


def secciones(usuario, local=True):
    """Opciones visibles del rol. Ocultarlas no basta: cada servicio revisa el permiso."""
    if not usuario.activo:
        return ()
    # Igual que la consola: con Supabase vinculado las cancelaciones no se resuelven aquí.
    return tuple(s for s in SECCIONES[usuario.rol] if local or s != "Cancelaciones")


class VentanaPrincipal(ctk.CTk):
    def __init__(self, acceso, usuarios, clientes=None, reservas=None, catalogo=None):
        super().__init__()
        self.acceso, self.usuarios, self.clientes = acceso, usuarios, clientes
        self.reservas, self.catalogo = reservas, catalogo
        self.local = not hasattr(reservas, "sincronizador")
        self.title("Servicio Aventura")
        self.geometry("1100x640")
        self.contenido = None
        self.botones = {}
        self.mostrar_inicio()

    def _cambiar(self, marco):
        if self.contenido is not None:
            self.contenido.destroy()
        self.contenido = marco
        marco.pack(fill="both", expand=True)

    def mostrar_inicio(self, aviso=""):
        self.acceso.cerrar_sesion()
        self.botones = {}
        self._cambiar(InicioSesion(self, self.acceso, self.mostrar_menu, aviso))

    def mostrar_menu(self, usuario):
        marco = ctk.CTkFrame(self, fg_color="transparent")
        barra = ctk.CTkFrame(marco)
        barra.pack(fill="x")
        ctk.CTkLabel(barra, text=f"{etiqueta_persona(usuario)}: {usuario.nombre_usuario} · "
                                 f"Rol: {usuario.rol.value.capitalize()}").pack(
            side="left", padx=12, pady=8)
        self.cerrar = ctk.CTkButton(barra, text="Cerrar sesión", width=130,
                                    command=lambda: self.mostrar_inicio("Sesión cerrada."))
        self.cerrar.pack(side="right", padx=12, pady=8)
        menu = ctk.CTkFrame(marco, width=200)
        menu.pack(side="left", fill="y", padx=(12, 0), pady=12)
        self.area = ctk.CTkFrame(marco, fg_color="transparent")
        self.area.pack(side="left", fill="both", expand=True, padx=12, pady=12)
        self.botones = {}
        for nombre in secciones(usuario, self.local):
            self.botones[nombre] = ctk.CTkButton(menu, text=nombre,
                                                 command=lambda n=nombre: self.abrir(n))
            self.botones[nombre].pack(fill="x", padx=10, pady=6)
        ctk.CTkLabel(self.area, text="Elige una opción del menú.").pack(pady=20)
        self._cambiar(marco)

    def abrir(self, nombre):
        if not self.revisar_sesion():
            return None
        for hijo in self.area.winfo_children():
            hijo.destroy()
        vista = VISTAS[nombre](self.area, self)
        vista.pack(fill="both", expand=True)
        return vista

    def revisar_sesion(self):
        """Como la consola: si la sesión venció o la cuenta cambió, vuelve al inicio."""
        try:
            self.acceso.actual()
            return True
        except (AccesoDenegado, Almacenamiento) as error:
            self.mostrar_inicio(mensaje_error(error))
            return False


def ejecutar(acceso, usuarios, clientes=None, reservas=None, catalogo=None):
    """Misma firma que la consola, para que arranque.py elija una de las dos."""
    ventana = VentanaPrincipal(acceso, usuarios, clientes, reservas, catalogo)
    try:
        ventana.mainloop()
    finally:
        acceso.cerrar_sesion()
