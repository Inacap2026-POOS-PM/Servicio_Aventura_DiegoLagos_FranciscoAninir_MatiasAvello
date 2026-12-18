"""Ventana principal: inicio de sesión, menú según el rol y cierre de sesión (H13, RF25)."""
import customtkinter as ctk

from dominio.errores import AccesoDenegado, Almacenamiento
from dominio.usuario import Rol
from presentacion.indicador_conexion import indicador
from presentacion.inicio_sesion import InicioSesion
from presentacion.mensajes import mensaje_error
from presentacion.tema import C, SECUNDARIO, aplicar_tema, elegir_fuente, mezclar
from presentacion.vista_administrador import (
    VistaActividadVendedores, VistaCancelaciones, VistaReportes, vista_destinos, vista_guias,
    vista_paquetes, vista_salidas)
from presentacion.vista_agente import (
    VistaBuscarReserva, VistaClientes, VistaMisVentas, vista_salidas_disponibles)
from presentacion.vista_perfil import VistaPerfil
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
    "Clientes": VistaClientes,
    "Mis ventas": VistaMisVentas,
    "Actividad de vendedores": VistaActividadVendedores,
    "Mi perfil": VistaPerfil,
}
CATALOGO = ("Destinos", "Guías", "Paquetes", "Salidas", "Cancelaciones", "Reportes")
SECCIONES = {
    Rol.SUPERADMINISTRADOR: ("Cuentas",) + CATALOGO + ("Actividad de vendedores", "Mi perfil"),
    Rol.ADMINISTRADOR: CATALOGO + ("Actividad de vendedores", "Mi perfil"),
    Rol.VENDEDOR: ("Salidas disponibles", "Buscar reserva", "Clientes", "Mis ventas", "Mi perfil"),
}
# Ícono, color y descripción del mosaico de cada sección.
MOSAICOS = {
    "Cuentas": ("☺", "#2DD4BF", "Crea, edita y desactiva cuentas del personal"),
    "Destinos": ("⚑", "#60A5FA", "Lugares que forman cada paquete"),
    "Guías": ("⛑", "#FBBF24", "Contacto y días disponibles"),
    "Paquetes": ("❖", "#A78BFA", "Recorridos que combinan destinos"),
    "Salidas": ("◷", "#4ADE80", "Fechas, cupos y precios de cada paquete"),
    "Cancelaciones": ("↩", "#FB7185", "Aprueba o rechaza devoluciones"),
    "Reportes": ("▤", "#FB923C", "Ventas y ocupación por período"),
    "Salidas disponibles": ("✈", "#4ADE80", "Fechas con cupos: reserva y registra clientes"),
    "Buscar reserva": ("⌕", "#60A5FA", "Historial, detalle y comprobante por RUT o código"),
    "Clientes": ("☻", "#2DD4BF", "Ficha, historial y contacto del cliente"),
    "Mis ventas": ("$", "#FBBF24", "Tus ventas del período, sin costos internos"),
    "Actividad de vendedores": ("☷", "#F472B6", "Ventas de cada vendedor por fecha de compra"),
    "Mi perfil": ("⚙", "#94A3B8", "Tus datos y cambio de contraseña"),
}


def secciones(usuario, local=True):
    """Opciones visibles del rol. Ocultarlas no basta: cada servicio revisa el permiso."""
    if not usuario.activo:
        return ()
    # Igual que la consola: con Supabase vinculado las cancelaciones no se resuelven aquí.
    return tuple(s for s in SECCIONES[usuario.rol] if local or s != "Cancelaciones")


class VentanaPrincipal(ctk.CTk):
    def __init__(self, acceso, usuarios, clientes=None, reservas=None, catalogo=None):
        aplicar_tema()
        super().__init__()
        elegir_fuente()
        self.acceso, self.usuarios, self.clientes = acceso, usuarios, clientes
        self.reservas, self.catalogo = reservas, catalogo
        self.local = not hasattr(reservas, "sincronizador")
        self.title("Servicio Aventura")
        self.geometry("1100x680")
        self.minsize(1000, 640)
        self.contenido = self.usuario = self.vista = None
        self.botones = {}
        self.bind("<Escape>", lambda _evento: self.volver_inicio())
        self.mostrar_inicio()

    def _cambiar(self, marco):
        if self.contenido is not None:
            self.contenido.destroy()
        self.contenido = marco
        self.vista = None
        marco.pack(fill="both", expand=True)

    def mostrar_inicio(self, aviso=""):
        self.acceso.cerrar_sesion()
        self.usuario = None
        self.botones = {}
        self._cambiar(InicioSesion(self, self.acceso, self.mostrar_menu, aviso))

    def _pagina(self):
        """Página con la barra superior: usuario, rol, modo y Cerrar sesión."""
        marco = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        barra = ctk.CTkFrame(marco, fg_color="transparent")
        barra.pack(fill="x", padx=28, pady=(14, 0))
        ctk.CTkLabel(barra, text="⛰", font=ctk.CTkFont(size=24),
                     text_color=C["primario"]).pack(side="left")
        ctk.CTkLabel(barra, text="Viajes Aventura", font=ctk.CTkFont(size=17, weight="bold")).pack(
            side="left", padx=8)
        self.cerrar = ctk.CTkButton(barra, text="Cerrar sesión", width=130, height=38,
                                    command=lambda: self.mostrar_inicio("Sesión cerrada."),
                                    **SECUNDARIO)
        self.cerrar.pack(side="right")
        datos = ctk.CTkFrame(barra, fg_color="transparent")
        datos.pack(side="right", padx=14)
        ctk.CTkLabel(datos, text=self.usuario.nombre_usuario, height=17,
                     font=ctk.CTkFont(weight="bold")).pack(anchor="e")
        ctk.CTkLabel(datos, text=self.usuario.rol.value.capitalize(), height=15,
                     font=ctk.CTkFont(size=12), text_color=C["texto_suave"]).pack(anchor="e")
        circulo = ctk.CTkFrame(barra, width=38, height=38, corner_radius=19,
                               fg_color=C["primario"])
        circulo.pack(side="right")
        ctk.CTkLabel(circulo, text=self.usuario.nombre_usuario[:2].upper(), width=0, height=0,
                     text_color=C["primario_texto"], font=ctk.CTkFont(weight="bold")).place(
            relx=0.5, rely=0.5, anchor="center")
        self._mostrar_conexion(barra, marco)
        self.area = ctk.CTkFrame(marco, fg_color="transparent")
        self.area.pack(fill="both", expand=True, padx=28, pady=(14, 20))
        return marco

    def _mostrar_conexion(self, barra, marco):
        sincronizador = getattr(self.reservas, "sincronizador", None)
        etiqueta = ctk.CTkLabel(barra, text="", corner_radius=10, height=24, padx=10,
                                font=ctk.CTkFont(size=12, weight="bold"))
        etiqueta.pack(side="right", padx=16)
        self.etiqueta_conexion = etiqueta
        ayuda = ctk.CTkLabel(marco, text="", justify="left", padx=12, pady=8,
                             fg_color=C["superficie"], corner_radius=8)
        anterior = None
        temporizador = None

        def mostrar(_evento):
            ayuda.place(relx=0.65, y=58, anchor="n")
            ayuda.lift()

        def actualizar():
            nonlocal anterior, temporizador
            actual = indicador(sincronizador)
            if actual != anterior:
                texto, color, detalle = actual
                etiqueta.configure(text="● " + texto, text_color=color,
                                   fg_color=mezclar(color, C["superficie"], 0.2))
                ayuda.configure(text=detalle)
                anterior = actual
            if sincronizador is not None:
                # Cancelar el temporizador cuando se destruye la página.
                temporizador = self.after(1000, actualizar)

        def cancelar(evento):
            if evento.widget is marco and temporizador is not None:
                self.after_cancel(temporizador)

        # CTkFrame delega bind al lienzo interno. Usar el marco Tk real.
        import tkinter as tk
        tk.Misc.bind(marco, "<Destroy>", cancelar, add="+")
        etiqueta.bind("<Enter>", mostrar)
        etiqueta.bind("<Leave>", lambda _e: ayuda.place_forget())
        actualizar()

    def mostrar_menu(self, usuario):
        """Inicio con un mosaico por cada opción del rol."""
        self.usuario = usuario
        marco = self._pagina()
        ctk.CTkLabel(self.area, text=f"Hola, {usuario.nombre_usuario}", height=36,
                     font=ctk.CTkFont(size=30, weight="bold")).pack(anchor="w")
        ctk.CTkLabel(self.area, text="¿Qué quieres hacer hoy?", font=ctk.CTkFont(size=15),
                     text_color=C["texto_suave"]).pack(anchor="w", pady=(0, 18))
        grilla = ctk.CTkFrame(self.area, fg_color="transparent")
        grilla.pack(fill="x")
        nombres = secciones(usuario, self.local)
        # Con más de 8 opciones, 5 columnas: tres filas no caben en el alto inicial de 680 px.
        columnas = 5 if len(nombres) > 8 else 4 if len(nombres) > 4 else max(len(nombres), 2)
        for columna in range(columnas):
            grilla.grid_columnconfigure(columna, weight=1, uniform="mosaico")
        self.botones = {}
        for i, nombre in enumerate(nombres):
            mosaico = self._mosaico(grilla, nombre, 160 if columnas >= 4 else 400)
            mosaico.grid(row=i // columnas, column=i % columnas, sticky="nsew", pady=(0, 14),
                         padx=(0 if i % columnas == 0 else 7,
                               0 if i % columnas == columnas - 1 else 7))
            self.botones[nombre] = mosaico
        ctk.CTkLabel(self.area, text="Consejo: presiona Esc en cualquier sección para volver aquí.",
                     font=ctk.CTkFont(size=12), text_color=C["texto_suave"]).pack(anchor="w")
        self._cambiar(marco)

    def _mosaico(self, padre, nombre, ancho_texto):
        icono, color, descripcion = MOSAICOS[nombre]
        caja = ctk.CTkFrame(padre, corner_radius=16, border_width=1, cursor="hand2")
        fondo = ctk.CTkFrame(caja, width=48, height=48, corner_radius=14,
                             fg_color=mezclar(color, C["superficie"], 0.16))
        fondo.pack(anchor="w", padx=18, pady=(18, 12))
        ctk.CTkLabel(fondo, text=icono, text_color=color, width=0, height=0,
                     font=ctk.CTkFont(size=22, weight="bold")).place(relx=0.5, rely=0.5,
                                                                     anchor="center")
        ctk.CTkLabel(caja, text=nombre, font=ctk.CTkFont(size=17, weight="bold"),
                     anchor="w", justify="left", wraplength=ancho_texto).pack(fill="x", padx=18)
        ctk.CTkLabel(caja, text=descripcion, text_color=C["texto_suave"], anchor="nw",
                     justify="left", wraplength=ancho_texto, height=38).pack(fill="x", padx=18)
        ctk.CTkLabel(caja, text="→", font=ctk.CTkFont(size=16), text_color=C["texto_suave"],
                     anchor="e").pack(fill="x", padx=18, pady=(4, 14))
        _clicable(caja, lambda: self.abrir(nombre),
                  lambda: caja.configure(fg_color=C["superficie_hover"], border_color=color),
                  lambda: caja.configure(fg_color=C["superficie"], border_color=C["borde"]))
        return caja

    def abrir(self, nombre):
        if not self.revisar_sesion():
            return None
        marco = self._pagina()
        migas = ctk.CTkFrame(self.area, fg_color="transparent")
        migas.pack(fill="x", pady=(0, 12))
        ctk.CTkButton(migas, text="← Inicio", width=92, height=32, corner_radius=8,
                      command=self.volver_inicio, **SECUNDARIO).pack(side="left")
        ctk.CTkLabel(migas, text=f"Inicio / {nombre}", text_color=C["texto_suave"]).pack(
            side="left", padx=12)
        self._cambiar(marco)
        self.vista = VISTAS[nombre](self.area, self)
        self.vista.pack(fill="both", expand=True)
        return self.vista

    def volver_inicio(self):
        if self.vista is not None and self.revisar_sesion():
            self.mostrar_menu(self.usuario)

    def revisar_sesion(self):
        """Como la consola: si la sesión venció o la cuenta cambió, vuelve al inicio."""
        try:
            self.acceso.actual()
            return True
        except (AccesoDenegado, Almacenamiento) as error:
            self.mostrar_inicio(mensaje_error(error))
            return False


def _clicable(widget, accion, al_entrar, al_salir):
    """Todo el mosaico responde al clic, no solo el texto."""
    widget.bind("<Button-1>", lambda _evento: accion())
    widget.bind("<Enter>", lambda _evento: al_entrar())
    widget.bind("<Leave>", lambda _evento: al_salir())
    for hijo in widget.winfo_children():
        _clicable(hijo, accion, al_entrar, al_salir)


def ejecutar(acceso, usuarios, clientes=None, reservas=None, catalogo=None):
    """Misma firma que la consola, para que arranque.py elija una de las dos."""
    ventana = VentanaPrincipal(acceso, usuarios, clientes, reservas, catalogo)
    try:
        ventana.mainloop()
    finally:
        acceso.cerrar_sesion()