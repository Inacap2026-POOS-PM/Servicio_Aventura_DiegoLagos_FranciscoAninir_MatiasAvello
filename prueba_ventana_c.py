"""PRUEBA DE DISEÑO (propuesta C) para la ventana gráfica de Viajes Aventura.

No modifica ningún archivo del proyecto. Usa los mismos servicios, permisos y base
de datos que main.py, así que lo que hagas aquí (crear cuentas, aprobar
cancelaciones) queda guardado en tu base real.

Copiar este archivo en la carpeta principal del proyecto (junto a main.py) y ejecutar:
    .\\.venv\\Scripts\\python.exe prueba_ventana_c.py
"""
import os
import tkinter.font as tkfont
from pathlib import Path
from tkinter import messagebox, ttk

import customtkinter as ctk

from aplicacion.servicio_clientes import ClienteYaRegistrado
from dominio.cliente import Cliente, normalizar_correo_cliente, normalizar_rut
from dominio.datos_contacto import normalizar_nombre, normalizar_telefono
from dominio.errores import AccesoDenegado, Almacenamiento, DatosInvalidos, ErrorAgencia
from dominio.pago import Pago, validar_entero_positivo
from dominio.reserva import SinCupos, SolicitudReserva, normalizar_codigo, normalizar_observaciones
from dominio.usuario import DatosCuenta, Rol
from presentacion.formulario_paquete import convertir_fecha
from presentacion.mensajes import mensaje_error
from presentacion.ventana_principal import secciones as secciones_originales

C = dict(fondo="#12161C", superficie="#1B2129", superficie_hover="#242C37", borde="#2B3440",
         texto="#E9EEF4", texto_suave="#8E9BAB", primario="#F2B33D", primario_hover="#DDA02A",
         primario_texto="#1D1606", entrada="#151A21", cabecera="#232B35",
         cabecera_texto="#C9D3DE", seleccion="#3B321D", seleccion_texto="#F8D58A",
         fila_par="#1F2630", exito="#34D399", peligro="#F87171")

# Ícono, color y descripción de cada sección del menú.
SECCIONES = {
    "Cuentas": ("☺", "#2DD4BF", "Crea, edita y desactiva cuentas del personal"),
    "Destinos": ("⚑", "#60A5FA", "Lugares que forman cada paquete"),
    "Guías": ("⛑", "#FBBF24", "Contacto y días disponibles"),
    "Paquetes": ("❖", "#A78BFA", "Recorridos que combinan destinos"),
    "Salidas": ("◷", "#4ADE80", "Historial de fechas, cupos y precios"),
    "Cancelaciones": ("↩", "#FB7185", "Aprueba o rechaza devoluciones"),
    "Reportes": ("▤", "#FB923C", "Ventas y ocupación por período"),
    "Nueva reserva": ("＋", "#F2B33D", "Cliente, salida, cupos y pago en una pantalla"),
    "Clientes": ("☺", "#2DD4BF", "Registra clientes o consúltalos por RUT"),
    "Salidas disponibles": ("✈", "#4ADE80", "Fechas con cupos, filtros por fecha y cupos"),
    "Buscar reserva": ("⌕", "#60A5FA", "Historial por RUT o código VA-…"),
    "Modificar reserva": ("✎", "#FB923C", "Corrige observaciones o cancela cupos"),
    "Estado de solicitudes": ("⟲", "#A78BFA", "Reservas enviadas a Supabase"),
}
MEDIOS = {"Efectivo": "efectivo", "Débito": "debito", "Crédito": "credito",
          "Transferencia": "transferencia"}
MOVILIZACION = {"Sí": True, "No": False, "Sin informar": None}
ESTADOS_SOLICITUD = {
    "pendiente": "Pendiente de confirmación",
    "confirmada": "Reserva confirmada; pago registrado",
    "requiere_revision": "No confirmada; revisar cupos, precio o permisos",
}
AVISOS_SINCRONIZACION = {
    "requiere_vinculacion": "El responsable debe volver a vincular Supabase.",
    "sin_vincular": "El responsable debe vincular Supabase.",
    "revisar_configuracion": "El responsable debe revisar la sincronización.",
    "pendiente": "La sincronización está pendiente. Se reintentará automáticamente.",
    "al_dia": "Último envío completado.",
    "listo": "Sincronización preparada.",
}
ROLES = {"Vendedor": Rol.VENDEDOR, "Administrador": Rol.ADMINISTRADOR}
CAMPOS = (("nombre_usuario", "Usuario"), ("nombre", "Nombre completo"),
          ("telefono", "Teléfono (+569…)"), ("correo", "Correo"))
SOLO_CONSOLA = "Para crear o modificar usa el menú de consola."


def clp(valor):
    return "$" + f"{valor:,}".replace(",", ".") if isinstance(valor, int) else str(valor)


def entero(texto, obligatorio=True):
    """Igual que leer_entero de la consola: entero positivo dentro del rango permitido."""
    texto = texto.strip()
    if not texto and not obligatorio:
        return None
    if not texto.isascii() or not texto.isdigit() or len(texto) > 19:
        raise DatosInvalidos("Ingresa un número entero positivo válido.")
    numero = int(texto)
    validar_entero_positivo(numero)
    return numero


def como_texto(validador):
    """Igual que leer_validado de la consola: valida y devuelve el texto escrito.

    El servicio normaliza el dato; si se le pasara ya normalizado, algunos campos
    (como el RUT) no volverían a validar.
    """
    def validar(texto):
        validador(texto)
        return texto
    return validar


def fecha_opcional(texto):
    texto = texto.strip()
    return convertir_fecha(texto) if texto else None


def clave_busqueda(texto):
    """Igual que en vista_reservas.py: código VA-… o RUT."""
    texto = texto.strip()
    return normalizar_codigo(texto) if texto.upper().startswith("VA-") else normalizar_rut(texto)


def contar(cantidad, singular, plural):
    return f"{cantidad} {singular if cantidad == 1 else plural}"


def mezclar(color, fondo, t):
    a = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(fondo[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02x}" for x, y in zip(a, b))


def vaciar(campo):
    """Borra el campo y repone su texto de ayuda (CTkEntry solo lo repone al perder el foco)."""
    campo.delete(0, "end")
    if campo.focus_get() is not getattr(campo, "_entry", None) and hasattr(
            campo, "_activate_placeholder"):
        campo._activate_placeholder()


def hacer_clicable(widget, accion, al_entrar, al_salir):
    """Toda la tarjeta responde al clic, no solo el texto."""
    widget.bind("<Button-1>", lambda _e: accion())
    widget.bind("<Enter>", lambda _e: al_entrar())
    widget.bind("<Leave>", lambda _e: al_salir())
    for hijo in widget.winfo_children():
        hacer_clicable(hijo, accion, al_entrar, al_salir)


# =============================================================================
# Ventana principal
# =============================================================================
class VentanaC(ctk.CTk):
    def __init__(self, acceso, usuarios, clientes, reservas, catalogo, seguridad, local=True):
        ctk.set_appearance_mode("dark")
        super().__init__(fg_color=C["fondo"])
        from aplicacion.servicio_cancelaciones import ServicioCancelaciones
        from aplicacion.servicio_reportes import ServicioReportes
        self.acceso, self.usuarios, self.clientes = acceso, usuarios, clientes
        self.reservas, self.catalogo, self.local = reservas, catalogo, local
        self.cancelaciones = ServicioCancelaciones(acceso, seguridad)
        self.reportes = ServicioReportes(acceso)
        self.title("Servicio Aventura · Prueba de diseño C")
        self.geometry("1100x680")
        self.minsize(1000, 640)
        disponibles = set(tkfont.families())
        self.familia = next((f for f in ("Segoe UI", "Inter", "Roboto") if f in disponibles),
                            "TkDefaultFont")
        self.marco = self.usuario = self.vista = None
        self.datos_apertura = {}
        self.bind("<Escape>", lambda _e: self.volver_inicio())
        self.mostrar_inicio()

    # --- Piezas comunes ------------------------------------------------------
    def fuente(self, tamano, peso="normal"):
        return ctk.CTkFont(family=self.familia, size=tamano, weight=peso)

    def circulo(self, padre, texto, fondo, color, tam=38, tamano=13, radio=None):
        caja = ctk.CTkFrame(padre, width=tam, height=tam, fg_color=fondo,
                            corner_radius=tam // 2 if radio is None else radio)
        ctk.CTkLabel(caja, text=texto, text_color=color, font=self.fuente(tamano, "bold"),
                     width=0, height=0).place(relx=0.5, rely=0.5, anchor="center")
        return caja

    def pildora(self, padre, texto, color):
        return ctk.CTkLabel(padre, text=texto, fg_color=mezclar(color, C["superficie"], 0.2),
                            text_color=color, corner_radius=10, height=24, padx=10,
                            font=self.fuente(12, "bold"))

    def entrada(self, padre, ancho, ejemplo="", show=None):
        return ctk.CTkEntry(padre, width=ancho, height=38, corner_radius=10, border_width=1,
                            border_color=C["borde"], fg_color=C["entrada"],
                            text_color=C["texto"], placeholder_text=ejemplo,
                            placeholder_text_color=C["texto_suave"], font=self.fuente(13),
                            show=show)

    def boton(self, padre, texto, comando, tipo="primario", ancho=120):
        estilos = {
            "primario": dict(fg_color=C["primario"], hover_color=C["primario_hover"],
                             text_color=C["primario_texto"]),
            "secundario": dict(fg_color=C["superficie_hover"], hover_color=C["borde"],
                               text_color=C["texto"]),
            "exito": dict(fg_color=C["exito"], hover_color=mezclar(C["exito"], C["fondo"], 0.8),
                          text_color="#06261A"),
            "peligro": dict(fg_color="transparent", border_width=1, border_color=C["peligro"],
                            hover_color=mezclar(C["peligro"], C["fondo"], 0.15),
                            text_color=C["peligro"]),
        }
        return ctk.CTkButton(padre, text=texto, command=comando, width=ancho, height=38,
                             corner_radius=10, font=self.fuente(13, "bold"), **estilos[tipo])

    def tarjeta(self, padre, titulo, subtitulo=""):
        """Tarjeta con título. Devuelve (tarjeta, interior); el interior usa grid."""
        caja = ctk.CTkFrame(padre, fg_color=C["superficie"], corner_radius=16, border_width=1,
                            border_color=C["borde"])
        interior = ctk.CTkFrame(caja, fg_color="transparent")
        interior.pack(fill="both", expand=True, padx=20, pady=18)
        ctk.CTkLabel(interior, text=titulo, font=self.fuente(17, "bold"), text_color=C["texto"],
                     height=24).grid(row=0, column=0, columnspan=3, sticky="w")
        if subtitulo:
            ctk.CTkLabel(interior, text=subtitulo, font=self.fuente(12),
                         text_color=C["texto_suave"], height=18).grid(row=1, column=0,
                                                                     columnspan=3, sticky="w")
        return caja, interior

    def campo_grid(self, padre, fila, columna, etiqueta, ancho, ejemplo="", show=None,
                   columnas=1):
        """Etiqueta fija arriba y campo abajo, en dos filas de una grilla."""
        ctk.CTkLabel(padre, text=etiqueta, font=self.fuente(12, "bold"), text_color=C["texto"],
                     height=20).grid(row=fila, column=columna, columnspan=columnas, sticky="w",
                                     padx=(0, 10), pady=(10, 2))
        campo = self.entrada(padre, ancho, ejemplo, show)
        campo.grid(row=fila + 1, column=columna, columnspan=columnas, sticky="w", padx=(0, 10))
        return campo

    def segmentado(self, padre, valores, ancho):
        return ctk.CTkSegmentedButton(padre, values=valores, width=ancho, height=36,
                                      dynamic_resizing=False, corner_radius=10,
                                      font=self.fuente(13), fg_color=C["entrada"],
                                      selected_color=mezclar(C["primario"], C["superficie"], 0.45),
                                      selected_hover_color=mezclar(C["primario"], C["superficie"],
                                                                   0.55),
                                      unselected_color=C["entrada"],
                                      unselected_hover_color=C["superficie_hover"],
                                      text_color=C["texto"])

    def nuevo_marco(self):
        if self.marco is not None:
            self.marco.destroy()
        self.marco = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        self.marco.pack(fill="both", expand=True)
        self.vista = None
        return self.marco

    # --- Inicio de sesión ----------------------------------------------------
    def mostrar_inicio(self, aviso=""):
        self.acceso.cerrar_sesion()
        self.usuario = None
        marco = self.nuevo_marco()
        tarjeta = ctk.CTkFrame(marco, fg_color=C["superficie"], corner_radius=20, border_width=1,
                               border_color=C["borde"])
        tarjeta.place(relx=0.5, rely=0.5, anchor="center")
        caja = ctk.CTkFrame(tarjeta, fg_color="transparent")
        caja.pack(padx=40, pady=34)
        self.circulo(caja, "⛰", mezclar(C["primario"], C["superficie"], 0.18), C["primario"],
                     tam=64, tamano=30, radio=18).pack(pady=(0, 14))
        ctk.CTkLabel(caja, text="Viajes Aventura", font=self.fuente(24, "bold"),
                     text_color=C["texto"]).pack()
        ctk.CTkLabel(caja, text="Ingresa con tu cuenta de la agencia", font=self.fuente(13),
                     text_color=C["texto_suave"]).pack(pady=(0, 22))
        campos = {}
        for clave, texto, show in (("usuario", "Usuario", None), ("clave", "Contraseña", "•")):
            ctk.CTkLabel(caja, text=texto, font=self.fuente(13, "bold"),
                         text_color=C["texto"]).pack(anchor="w", pady=(0, 4))
            campos[clave] = self.entrada(caja, 340, "Tu " + texto.lower(), show)
            campos[clave].configure(height=42)
            campos[clave].pack(pady=(0, 14))
        self.campo_usuario, self.campo_clave = campos["usuario"], campos["clave"]
        self.caja_aviso = ctk.CTkFrame(caja, corner_radius=10, fg_color=C["superficie"])
        self.texto_aviso = ctk.CTkLabel(self.caja_aviso, text="", wraplength=290, justify="left",
                                        anchor="w", font=self.fuente(12))
        self.texto_aviso.pack(side="left", padx=12, pady=8)
        self.boton(caja, "Entrar", self.entrar, ancho=340).pack(side="bottom")
        self.campo_usuario.bind("<Return>", lambda _e: self.campo_clave.focus_set())
        self.campo_clave.bind("<Return>", lambda _e: self.entrar())
        campo = self.campo_usuario
        self.after(100, lambda: campo.winfo_exists() and campo.focus_set())
        if aviso:
            self.aviso_inicio(aviso, error=False)

    def aviso_inicio(self, texto, error=True):
        color = C["peligro"] if error else C["texto_suave"]
        self.caja_aviso.configure(fg_color=mezclar(color, C["superficie"], 0.14))
        self.texto_aviso.configure(text=("✕  " if error else "ⓘ  ") + texto, text_color=color)
        self.caja_aviso.pack(fill="x", pady=(0, 16))
        self.campo_clave.configure(border_color=C["peligro"] if error else C["borde"])

    def entrar(self):
        try:
            usuario = self.acceso.iniciar_sesion(self.campo_usuario.get(), self.campo_clave.get())
        except ErrorAgencia as error:
            # Mismo aviso para usuario inexistente, clave incorrecta o cuenta bloqueada.
            vaciar(self.campo_clave)
            self.aviso_inicio(mensaje_error(error))
            return
        self.usuario = usuario
        self.mostrar_menu()

    # --- Inicio con mosaicos -------------------------------------------------
    def barra_superior(self, marco):
        barra = ctk.CTkFrame(marco, fg_color="transparent", height=52)
        barra.pack(fill="x", padx=28, pady=(14, 0))
        ctk.CTkLabel(barra, text="⛰", font=self.fuente(24),
                     text_color=C["primario"]).pack(side="left")
        ctk.CTkLabel(barra, text="Viajes Aventura", font=self.fuente(17, "bold"),
                     text_color=C["texto"]).pack(side="left", padx=8)
        self.cerrar = self.boton(barra, "Cerrar sesión",
                                 lambda: self.mostrar_inicio("Sesión cerrada."), "secundario")
        self.cerrar.pack(side="right")
        datos = ctk.CTkFrame(barra, fg_color="transparent")
        datos.pack(side="right", padx=14)
        ctk.CTkLabel(datos, text=self.usuario.nombre_usuario, font=self.fuente(13, "bold"),
                     text_color=C["texto"], height=17).pack(anchor="e")
        ctk.CTkLabel(datos, text=self.usuario.rol.value.capitalize(), font=self.fuente(12),
                     text_color=C["texto_suave"], height=15).pack(anchor="e")
        self.circulo(barra, self.usuario.nombre_usuario[:2].upper(), C["primario"],
                     C["primario_texto"]).pack(side="right")
        modo = ("●  Modo local", C["exito"]) if self.local else ("●  Vinculado a Supabase",
                                                                  "#60A5FA")
        self.pildora(barra, *modo).pack(side="right", padx=16)

    def mostrar_menu(self):
        if not self.revisar_sesion():
            return
        marco = self.nuevo_marco()
        self.barra_superior(marco)
        cuerpo = ctk.CTkFrame(marco, fg_color="transparent")
        cuerpo.pack(fill="both", expand=True, padx=28, pady=(18, 0))
        ctk.CTkLabel(cuerpo, text=f"Hola, {self.usuario.nombre_usuario}",
                     font=self.fuente(30, "bold"), text_color=C["texto"],
                     height=36).pack(anchor="w")
        ctk.CTkLabel(cuerpo, text="¿Qué quieres hacer hoy?", font=self.fuente(15),
                     text_color=C["texto_suave"]).pack(anchor="w", pady=(0, 18))
        grilla = ctk.CTkFrame(cuerpo, fg_color="transparent")
        grilla.pack(fill="x")
        self.botones = {}
        nombres = self.secciones()
        columnas = {1: 2, 2: 2, 3: 3, 4: 4, 5: 3, 6: 3}.get(len(nombres), 4)
        for columna in range(columnas):
            grilla.grid_columnconfigure(columna, weight=1, uniform="mosaico")
        for i, nombre in enumerate(nombres):
            mosaico = self.mosaico(grilla, nombre, {2: 420, 3: 280, 4: 200}[columnas])
            mosaico.grid(row=i // columnas, column=i % columnas, sticky="nsew", pady=(0, 14),
                         padx=(0 if i % columnas == 0 else 7,
                               0 if i % columnas == columnas - 1 else 7))
            self.botones[nombre] = mosaico
        consejo = "Consejo: presiona Esc en cualquier sección para volver aquí."
        if self.usuario.rol is not Rol.VENDEDOR:
            consejo += " Crear o modificar el catálogo sigue en el menú de consola."
        ctk.CTkLabel(cuerpo, text=consejo, font=self.fuente(12),
                     text_color=C["texto_suave"], wraplength=1000, justify="left",
                     anchor="w").pack(anchor="w")

    def secciones(self):
        """Mismas reglas que la ventana original y, para el vendedor, las opciones de la consola:
        1-2 clientes, 3 reservar, 4 solicitudes (Supabase), 5/8 salidas, 6 historial,
        7 modificar o cancelar (solo modo local)."""
        nombres = list(secciones_originales(self.usuario, self.local))
        if self.usuario.rol is Rol.VENDEDOR and nombres:
            nombres = ["Nueva reserva", "Clientes", "Salidas disponibles", "Buscar reserva"]
            if self.local:
                nombres.append("Modificar reserva")
            elif hasattr(self.reservas, "listar_solicitudes"):
                nombres.append("Estado de solicitudes")
        return tuple(nombres)

    def resumen(self, nombre):
        """Dato corto bajo cada mosaico. Usa las mismas consultas que las vistas."""
        consultas = {
            "Cuentas": (self.usuarios.listar,
                        lambda d: contar(sum(u.activo for u in d), "activa", "activas")),
            "Destinos": (lambda: self.catalogo.listar_destinos(solo_disponibles=False),
                         lambda d: contar(len(d), "destino", "destinos")),
            "Guías": (self.catalogo.listar_guias, lambda d: contar(len(d), "guía", "guías")),
            "Paquetes": (self.catalogo.listar_paquetes,
                         lambda d: contar(sum(p.activo for p in d), "activo", "activos")),
            "Salidas": (self.catalogo.historial_salidas,
                        lambda d: contar(len(d), "salida", "salidas")),
            "Cancelaciones": (self.cancelaciones.pendientes,
                              lambda d: contar(len(d), "pendiente", "pendientes")),
            "Salidas disponibles": (self.catalogo.listar_salidas_vigentes,
                                    lambda d: contar(len(d), "salida para vender",
                                                     "salidas para vender")),
        }
        if nombre not in consultas:
            return ""
        consulta, texto = consultas[nombre]
        try:
            return texto(consulta())
        except ErrorAgencia:
            return ""

    def mosaico(self, padre, nombre, ancho_texto=200):
        icono, color, descripcion = SECCIONES[nombre]
        meta = self.resumen(nombre)
        caja = ctk.CTkFrame(padre, fg_color=C["superficie"], corner_radius=16, border_width=1,
                            border_color=C["borde"], cursor="hand2")
        arriba = ctk.CTkFrame(caja, fg_color="transparent")
        arriba.pack(fill="x", padx=18, pady=(18, 12))
        self.circulo(arriba, icono, mezclar(color, C["superficie"], 0.16), color, tam=48,
                     tamano=22, radio=14).pack(side="left")
        if nombre == "Cancelaciones" and meta and not meta.startswith("0 "):
            self.pildora(arriba, meta, C["peligro"]).pack(side="right", anchor="n")
            meta = ""
        ctk.CTkLabel(caja, text=nombre, font=self.fuente(17, "bold"), text_color=C["texto"],
                     anchor="w").pack(fill="x", padx=18)
        ctk.CTkLabel(caja, text=descripcion, font=self.fuente(13), text_color=C["texto_suave"],
                     anchor="nw", justify="left", wraplength=ancho_texto, height=38).pack(fill="x",
                                                                                  padx=18)
        pie = ctk.CTkFrame(caja, fg_color="transparent")
        pie.pack(fill="x", padx=18, pady=(10, 16))
        ctk.CTkLabel(pie, text=meta, font=self.fuente(12), text_color=color).pack(side="left")
        ctk.CTkLabel(pie, text="→", font=self.fuente(16),
                     text_color=C["texto_suave"]).pack(side="right")
        hacer_clicable(caja, lambda: self.abrir(nombre),
                       lambda: caja.configure(fg_color=C["superficie_hover"], border_color=color),
                       lambda: caja.configure(fg_color=C["superficie"], border_color=C["borde"]))
        return caja

    # --- Secciones -----------------------------------------------------------
    def abrir(self, nombre, **datos):
        """datos: valores para precargar la pantalla (rut, salida o código)."""
        if not self.revisar_sesion():
            return None
        self.datos_apertura = datos
        marco = self.nuevo_marco()
        self.barra_superior(marco)
        cuerpo = ctk.CTkFrame(marco, fg_color="transparent")
        cuerpo.pack(fill="both", expand=True, padx=28, pady=(12, 20))
        migas = ctk.CTkFrame(cuerpo, fg_color="transparent")
        migas.pack(fill="x")
        ctk.CTkButton(migas, text="←  Inicio", width=92, height=32, corner_radius=8,
                      fg_color=C["superficie"], hover_color=C["superficie_hover"],
                      text_color=C["texto"], font=self.fuente(13),
                      command=self.volver_inicio).pack(side="left")
        ctk.CTkLabel(migas, text=f"Inicio  /  {nombre}", font=self.fuente(13),
                     text_color=C["texto_suave"]).pack(side="left", padx=12)
        self.vista = VISTAS[nombre](cuerpo, self)
        self.vista.pack(fill="both", expand=True, pady=(12, 0))
        return self.vista

    def volver_inicio(self):
        if self.usuario is not None and self.vista is not None:
            self.mostrar_menu()

    def revisar_sesion(self):
        """Si la sesión venció o la cuenta cambió, vuelve al inicio de sesión."""
        try:
            self.acceso.actual()
            return True
        except (AccesoDenegado, Almacenamiento) as error:
            self.mostrar_inicio(mensaje_error(error))
            return False


class Pantalla(ctk.CTkFrame):
    """Título, subtítulo, barra de herramientas y avisos. Base de todas las secciones."""

    def __init__(self, padre, ventana, titulo, subtitulo):
        super().__init__(padre, fg_color="transparent")
        self.ventana = ventana
        self.aviso = None
        fuente = ventana.fuente
        cabecera = ctk.CTkFrame(self, fg_color="transparent")
        cabecera.pack(fill="x")
        textos = ctk.CTkFrame(cabecera, fg_color="transparent")
        textos.pack(side="left")
        ctk.CTkLabel(textos, text=titulo, font=fuente(26, "bold"), text_color=C["texto"],
                     height=34).pack(anchor="w")
        ctk.CTkLabel(textos, text=subtitulo, font=fuente(13),
                     text_color=C["texto_suave"]).pack(anchor="w")
        # height=1: un CTkFrame vacío pide 200 px y abriría un hueco.
        self.barra = ctk.CTkFrame(cabecera, fg_color="transparent", width=1, height=1)
        self.barra.pack(side="right", anchor="s")

    def crear_aviso(self, ancho=1000):
        """Línea de avisos al pie de las pantallas de formulario."""
        self.aviso = ctk.CTkLabel(self, text="", font=self.ventana.fuente(13), anchor="w",
                                  justify="left", wraplength=ancho)
        self.aviso.pack(side="bottom", fill="x", pady=(10, 0))
        return self.aviso

    def avisar(self, texto, tipo="info"):
        color = {"info": C["texto_suave"], "ok": C["exito"], "error": C["peligro"]}[tipo]
        prefijo = {"info": "", "ok": "✓  ", "error": "✕  "}[tipo]
        self.aviso.configure(text=prefijo + texto if texto else "", text_color=color)

    def fallo(self, error, mensajes=None):
        """Muestra el error sin trazas ni SQL. Si la sesión venció, vuelve al inicio."""
        texto = next((m for tipo, m in (mensajes or {}).items() if isinstance(error, tipo)),
                     mensaje_error(error))
        self.avisar(texto, "error")
        if isinstance(error, AccesoDenegado):
            self.ventana.revisar_sesion()

    def ejecutar(self, accion, mensajes=None):
        """Devuelve (True, resultado) o (False, None). Nunca muestra trazas ni SQL."""
        try:
            return True, accion()
        except ErrorAgencia as error:
            self.fallo(error, mensajes)
        return False, None

    def validar_campos(self, reglas):
        """reglas: [(nombre, campo, validador)]. Devuelve {nombre: valor} o None.

        Marca en rojo el primer campo inválido, como la consola vuelve a pedir solo ese dato.
        """
        for _, campo, _ in reglas:
            campo.configure(border_color=C["borde"])
        valores = {}
        for nombre, campo, validador in reglas:
            try:
                valores[nombre] = validador(campo.get().strip())
            except ErrorAgencia as error:
                campo.configure(border_color=C["peligro"])
                campo.focus_set()
                self.avisar(f"{nombre}: {mensaje_error(error)}", "error")
                return None
        return valores


class Seccion(Pantalla):
    """Pantalla con tabla. Igual que Vista en componentes.py."""

    def __init__(self, padre, ventana, titulo, subtitulo, columnas, anchos, buscador=False,
                 horizontal=False, panel=0, apagar=None):
        super().__init__(padre, ventana, titulo, subtitulo)
        self.columnas, self.apagar = columnas, apagar
        self.todas, self.visibles = [], []
        fuente = ventana.fuente
        if buscador:
            self.filtro = ventana.entrada(self.barra, 260, "⌕   Filtrar esta tabla…")
            self.filtro.pack(side="right")
            self.filtro.bind("<KeyRelease>", lambda _e: self.filtrar())

        contenedor = ctk.CTkFrame(self, fg_color="transparent")
        contenedor.pack(fill="both", expand=True, pady=(14, 0))
        if panel:
            self.panel = ctk.CTkFrame(contenedor, fg_color=C["superficie"], corner_radius=16,
                                      border_width=1, border_color=C["borde"], width=panel)
            self.panel.pack(side="right", fill="y", padx=(14, 0))
            self.panel.pack_propagate(False)
        tarjeta = ctk.CTkFrame(contenedor, fg_color=C["superficie"], corner_radius=16,
                               border_width=1, border_color=C["borde"])
        tarjeta.pack(side="left", fill="both", expand=True)
        pie = ctk.CTkFrame(tarjeta, fg_color="transparent")
        pie.pack(side="bottom", fill="x", padx=18, pady=(0, 14))
        self.acciones = ctk.CTkFrame(pie, fg_color="transparent", width=1, height=1)
        self.acciones.pack(side="right")
        self.aviso = ctk.CTkLabel(pie, text="", font=fuente(13), anchor="w", justify="left",
                                  wraplength=330 if panel else 640)
        self.aviso.pack(side="left", fill="x", expand=True)
        ctk.CTkFrame(tarjeta, fg_color=C["borde"], height=1).pack(side="bottom", fill="x",
                                                                  padx=16, pady=(0, 12))
        rejilla = ctk.CTkFrame(tarjeta, fg_color="transparent")
        rejilla.pack(fill="both", expand=True, padx=16, pady=(16, 12))
        rejilla.grid_rowconfigure(0, weight=1)
        rejilla.grid_columnconfigure(0, weight=1)
        self.tabla = self._tabla(rejilla, anchos)
        self.tabla.grid(row=0, column=0, sticky="nsew")
        vertical = ctk.CTkScrollbar(rejilla, command=self.tabla.yview,
                                    button_color=C["borde"], button_hover_color=C["texto_suave"])
        vertical.grid(row=0, column=1, sticky="ns", padx=(4, 0))
        self.tabla.configure(yscrollcommand=vertical.set)
        if horizontal:
            barra_x = ctk.CTkScrollbar(rejilla, orientation="horizontal",
                                       command=self.tabla.xview, button_color=C["borde"],
                                       button_hover_color=C["texto_suave"])
            barra_x.grid(row=1, column=0, sticky="ew", pady=(4, 0))
            self.tabla.configure(xscrollcommand=barra_x.set)

    def _tabla(self, padre, anchos):
        escala = ctk.ScalingTracker.get_widget_scaling(padre)
        familia = self.ventana.familia
        estilo = ttk.Style(padre)
        estilo.theme_use("clam")
        nombre = "Aventura.Treeview"
        estilo.configure(nombre, background=C["superficie"], fieldbackground=C["superficie"],
                         foreground=C["texto"], borderwidth=0, relief="flat",
                         rowheight=int(36 * escala), font=(familia, int(-13 * escala)))
        estilo.configure(f"{nombre}.Heading", background=C["cabecera"],
                         foreground=C["cabecera_texto"], borderwidth=0, relief="flat",
                         bordercolor=C["cabecera"], lightcolor=C["cabecera"],
                         darkcolor=C["cabecera"], padding=(0, 9),
                         font=(familia, int(-12 * escala), "bold"))
        estilo.map(f"{nombre}.Heading", background=[("active", C["cabecera"])])
        estilo.map(nombre, background=[("selected", C["seleccion"])],
                   foreground=[("selected", C["seleccion_texto"])])
        estilo.layout(nombre, [("Treeview.treearea", {"sticky": "nswe"})])
        tabla = ttk.Treeview(padre, columns=self.columnas, show="headings", style=nombre,
                             selectmode="browse", height=8)
        for columna in self.columnas:
            tabla.heading(columna, text=f"  {columna}", anchor="w")
            tabla.column(columna, width=int(anchos.get(columna, 100) * escala), anchor="w",
                         minwidth=40)
        tabla.tag_configure("par", background=C["fila_par"])
        tabla.tag_configure("apagada", foreground=C["texto_suave"])
        return tabla

    # --- Mismo comportamiento que Vista (componentes.py) ---------------------
    def mostrar(self, filas, vacio="No hay datos para mostrar.", silencioso=False):
        self.todas = list(filas)
        self.filtrar()
        if not silencioso:
            self.avisar("" if self.todas else vacio)

    def filtrar(self):
        texto = self.filtro.get().strip().lower() if hasattr(self, "filtro") else ""
        self.visibles = [f for f in self.todas
                         if not texto or texto in " ".join(map(str, f)).lower()]
        self.tabla.delete(*self.tabla.get_children())
        for i, fila in enumerate(self.visibles):
            etiquetas = ["par"] if i % 2 else []
            if self.apagar and self.apagar(fila):
                etiquetas.append("apagada")
            self.tabla.insert("", "end", iid=str(i), values=[f"  {v}" for v in fila],
                              tags=etiquetas)

    def cargar(self, consulta, fila, vacio="No hay datos para mostrar.", silencioso=False):
        ok, datos = self.ejecutar(consulta)
        if ok:
            self.mostrar([fila(dato) for dato in datos], vacio, silencioso)
        return self

    def indice(self):
        """Posición de la fila elegida dentro de lo que se ve, o None."""
        elegida = self.tabla.selection()
        return int(elegida[0]) if elegida else None

    def seleccion(self):
        """Devuelve la fila elegida con sus valores originales (sin el relleno visual)."""
        elegida = self.tabla.selection()
        if not elegida:
            self.avisar("Selecciona una fila de la tabla.", "error")
            return None
        return self.visibles[int(elegida[0])]


# =============================================================================
# Vistas (misma lógica que vista_administrador.py, vista_agente.py y
# vista_superadministrador.py, con el diseño nuevo)
# =============================================================================
def vista_destinos(padre, v):
    vista = Seccion(padre, v, "Destinos", f"Catálogo completo. {SOLO_CONSOLA}",
                    ("ID", "Nombre", "Ubicación", "Entrada", "Estado"),
                    {"ID": 60, "Nombre": 260, "Ubicación": 260, "Entrada": 120, "Estado": 120},
                    buscador=True, apagar=lambda f: f[4] == "Retirado")
    return vista.cargar(lambda: v.catalogo.listar_destinos(solo_disponibles=False),
                        lambda d: (d.id_destino, d.nombre, d.ubicacion, clp(d.entrada_clp),
                                   "Disponible" if d.disponible else "Retirado"))


def vista_guias(padre, v):
    vista = Seccion(padre, v, "Guías", f"Contacto y días habilitados. {SOLO_CONSOLA}",
                    ("ID", "Nombre", "Teléfono", "Correo", "Días"),
                    {"ID": 60, "Nombre": 220, "Teléfono": 140, "Correo": 240, "Días": 220},
                    buscador=True)
    return vista.cargar(v.catalogo.listar_guias,
                        lambda g: (g.id_guia, g.nombre, g.telefono, g.correo,
                                   ", ".join(g.dias_habilitados)))


def vista_paquetes(padre, v):
    vista = Seccion(padre, v, "Paquetes", f"Recorridos y sus destinos. {SOLO_CONSOLA}",
                    ("ID", "Nombre", "Destinos", "Estado"),
                    {"ID": 60, "Nombre": 280, "Destinos": 420, "Estado": 110},
                    buscador=True, apagar=lambda f: f[3] == "Retirado")
    return vista.cargar(v.catalogo.listar_paquetes,
                        lambda p: (p.id_paquete, p.nombre,
                                   ", ".join(d.nombre for d in p.destinos),
                                   "Activo" if p.activo else "Retirado"))


def vista_salidas(padre, v):
    vista = Seccion(padre, v, "Salidas", f"Historial completo. {SOLO_CONSOLA}",
                    ("ID", "Paquete", "Inicio", "Término", "Vendidos", "Precio", "Estado"),
                    {"ID": 60, "Paquete": 260, "Inicio": 110, "Término": 110, "Vendidos": 100,
                     "Precio": 110, "Estado": 120}, buscador=True)
    return vista.cargar(v.catalogo.historial_salidas,
                        lambda s: (s.id_salida, s.paquete, s.inicio, s.termino,
                                   f"{s.cupos_vendidos}/{s.cupo_maximo}", clp(s.precio_clp),
                                   s.estado))


class VistaSalidasDisponibles(Seccion):
    """Opciones 5 y 8 de la consola: ver salidas y filtrarlas por fecha de inicio y cupos."""

    def __init__(self, padre, v):
        super().__init__(padre, v, "Salidas disponibles",
                         "Filtra por fecha y cupos. Elige una para ver su recorrido.",
                         ("ID", "Paquete", "Inicio", "Término", "Punto de encuentro",
                          "Cupos libres", "Precio"),
                         {"ID": 50, "Paquete": 230, "Inicio": 105, "Término": 105,
                          "Punto de encuentro": 200, "Cupos libres": 110, "Precio": 110})
        self.salidas = []
        self.desde = v.entrada(self.barra, 150, "Desde AAAA-MM-DD")
        self.hasta = v.entrada(self.barra, 150, "Hasta AAAA-MM-DD")
        self.cupos = v.entrada(self.barra, 80, "Cupos")
        for campo in (self.desde, self.hasta, self.cupos):
            campo.pack(side="left", padx=(0, 8))
            campo.bind("<Return>", lambda _e: self.consultar())
        v.boton(self.barra, "Filtrar", self.consultar, ancho=90).pack(side="left")
        v.boton(self.barra, "Limpiar", self.limpiar, "secundario", 90).pack(side="left", padx=(8, 0))
        v.boton(self.acciones, "＋  Reservar esta salida", self.reservar, ancho=200).pack(side="right")
        self.tabla.bind("<<TreeviewSelect>>", lambda _e: self.detalle())
        self.consultar()

    def consultar(self):
        datos = self.validar_campos([
            ("Desde", self.desde, fecha_opcional), ("Hasta", self.hasta, fecha_opcional),
            ("Cupos", self.cupos, lambda texto: entero(texto, obligatorio=False))])
        if datos is None:
            return
        if datos["Desde"] and datos["Hasta"] and datos["Hasta"] < datos["Desde"]:
            self.hasta.configure(border_color=C["peligro"])
            self.avisar("La fecha final debe ser igual o posterior a la inicial.", "error")
            return
        ok, salidas = self.ejecutar(lambda: self.ventana.catalogo.listar_salidas_vigentes(
            datos["Desde"], datos["Hasta"], datos["Cupos"] or 1))
        if not ok:
            return
        self.salidas = salidas
        self.mostrar([(s.id_salida, s.paquete, s.inicio, s.termino, s.lugar,
                       s.cupos_disponibles(), clp(s.precio_clp)) for s in salidas],
                     "No hay salidas para esta consulta.")
        if salidas:
            self.avisar(f"{contar(len(salidas), 'salida', 'salidas')}. Elige una para ver el "
                        "recorrido y las entradas incluidas.")

    def limpiar(self):
        for campo in (self.desde, self.hasta, self.cupos):
            vaciar(campo)
        self.consultar()

    def elegida(self):
        i = self.indice()
        return None if i is None else self.salidas[i]

    def detalle(self):
        """Lo mismo que muestra la consola: recorrido, entradas y aviso de tarifas."""
        s = self.elegida()
        if s is None:
            return
        lugares = ", ".join(f"{d.nombre} ({clp(d.entrada_clp)})" for d in s.destinos)
        texto = (f"Salida #{s.id_salida} · Recorrido: {lugares} · Entradas incluidas al "
                 f"publicar: {clp(s.entradas_clp)} por persona.")
        if sum(d.entrada_clp for d in s.destinos) != s.entradas_clp:
            texto += " Las tarifas cambiaron; se mantiene el precio publicado de la salida."
        self.avisar(texto)

    def reservar(self):
        s = self.elegida()
        if s is None:
            self.avisar("Elige una salida de la tabla.", "error")
            return
        self.ventana.abrir("Nueva reserva", salida=s.id_salida)


class VistaBuscarReserva(Seccion):
    """Opción 6 de la consola: historial por RUT o código, con filtros opcionales."""

    def __init__(self, padre, v):
        super().__init__(padre, v, "Buscar reserva", "Historial de compras de un cliente.",
                         ("Código", "Compra", "Estado", "Paquete", "Inicio", "Activos",
                          "Devueltos", "Pago", "Cancelación"),
                         {"Código": 300, "Compra": 150, "Estado": 100, "Paquete": 200,
                          "Inicio": 100, "Activos": 80, "Devueltos": 90, "Pago": 100,
                          "Cancelación": 130}, horizontal=True)
        self.registros = []
        self.valor = v.entrada(self.barra, 230, "RUT o código VA-…")
        self.vendedor = v.entrada(self.barra, 100, "ID vendedor")
        self.paquete = v.entrada(self.barra, 100, "ID paquete")
        for campo in (self.valor, self.vendedor, self.paquete):
            campo.pack(side="left", padx=(0, 8))
            campo.bind("<Return>", lambda _e: self.buscar())
        v.boton(self.barra, "Buscar", self.buscar, ancho=90).pack(side="left")
        if v.local:
            v.boton(self.acciones, "✎  Modificar o cancelar", self.modificar, "secundario",
                    190).pack(side="right")
        self.tabla.bind("<<TreeviewSelect>>", lambda _e: self.detalle())
        self.avisar("El RUT se puede escribir con o sin puntos. Vendedor y paquete son opcionales.")
        if v.datos_apertura.get("rut"):
            self.valor.insert(0, v.datos_apertura["rut"])
            self.buscar()

    def buscar(self):
        datos = self.validar_campos([
            ("RUT o código", self.valor, como_texto(clave_busqueda)),
            ("ID vendedor", self.vendedor, lambda texto: entero(texto, obligatorio=False)),
            ("ID paquete", self.paquete, lambda texto: entero(texto, obligatorio=False))])
        if datos is None:
            return
        ok, filas = self.ejecutar(lambda: self.ventana.reservas.buscar(
            datos["RUT o código"], datos["ID vendedor"], datos["ID paquete"]))
        if ok:
            self.registros = filas
            self.mostrar([(f["codigo"], f["fecha"], f["estado"], f["paquete"], f["inicio"],
                           f["activos"], f["devueltos"], clp(f["monto_clp"]),
                           "Total pendiente" if f["pendiente"] else "") for f in filas],
                         "No se encontraron reservas.")
            if filas:
                self.avisar("Elige una reserva para ver su detalle.")

    def detalle(self):
        i = self.indice()
        if i is None:
            return
        f = self.registros[i]
        texto = (f"Paquete {f['id_paquete']} {f['paquete']} · Salida {f['id_salida']} del "
                 f"{f['inicio']} al {f['termino']} · Vendedor {f['id_vendedor']} {f['vendedor']}"
                 f"\nComprados {f['cantidad_inicial']} · Devueltos {f['devueltos']} · Activos "
                 f"{f['activos']} · Pago original {clp(f['monto_clp'])} CLP · {f['medio']}")
        if f["pendiente"]:
            texto += " · Cancelación total pendiente."
        if f["observaciones"]:
            texto += "\nObservaciones: " + " ".join(f["observaciones"].split())
        self.avisar(texto)

    def modificar(self):
        i = self.indice()
        if i is None:
            self.avisar("Elige una reserva de la tabla.", "error")
            return
        self.ventana.abrir("Modificar reserva", codigo=self.registros[i]["codigo"])


class VistaClientes(Pantalla):
    """Opciones 1 y 2 de la consola: registrar cliente y buscarlo por RUT."""

    def __init__(self, padre, v):
        super().__init__(padre, v, "Clientes", "Registra un cliente nuevo o consulta uno por su RUT.")
        self.crear_aviso()
        self.cliente = None
        cuerpo = ctk.CTkFrame(self, fg_color="transparent")
        cuerpo.pack(fill="both", expand=True, pady=(14, 0))
        cuerpo.grid_columnconfigure((0, 1), weight=1, uniform="clientes")
        cuerpo.grid_rowconfigure(0, weight=1)

        caja, f = v.tarjeta(cuerpo, "Registrar cliente", "Todos los campos son obligatorios.")
        caja.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        self.nombre = v.campo_grid(f, 2, 0, "Nombre", 222)
        self.apellido = v.campo_grid(f, 2, 1, "Apellido", 222)
        self.rut = v.campo_grid(f, 4, 0, "RUT con guion", 222, "12.345.678-5")
        self.telefono = v.campo_grid(f, 4, 1, "Teléfono", 222, "+56912345678")
        self.correo = v.campo_grid(f, 6, 0, "Correo", 454, "ejemplo@gmail.com", columnas=2)
        botones = ctk.CTkFrame(f, fg_color="transparent")
        botones.grid(row=8, column=0, columnspan=2, sticky="w", pady=(18, 0))
        v.boton(botones, "Registrar cliente", self.registrar, ancho=222).pack(side="left")
        v.boton(botones, "Limpiar", self.limpiar, "secundario", 222).pack(side="left", padx=(10, 0))

        caja, g = v.tarjeta(cuerpo, "Buscar cliente", "Consulta sus datos de contacto por RUT.")
        caja.grid(row=0, column=1, sticky="nsew", padx=(7, 0))
        self.buscar_rut = v.entrada(g, 340, "RUT con guion, ej. 12.345.678-5")
        self.buscar_rut.grid(row=2, column=0, sticky="w", pady=(12, 0))
        self.buscar_rut.bind("<Return>", lambda _e: self.buscar())
        v.boton(g, "Buscar", self.buscar, ancho=104).grid(row=2, column=1, sticky="w",
                                                          padx=(10, 0), pady=(12, 0))
        ficha = ctk.CTkFrame(g, fg_color=C["entrada"], corner_radius=12)
        ficha.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(14, 0))
        self.valores = {}
        for i, etiqueta in enumerate(("Nombre", "Apellido", "Teléfono", "Correo")):
            ctk.CTkLabel(ficha, text=etiqueta, font=v.fuente(12), text_color=C["texto_suave"],
                         width=80, anchor="w").grid(row=i, column=0, sticky="w", padx=(16, 8),
                                                    pady=(12 if i == 0 else 4, 12 if i == 3 else 4))
            self.valores[etiqueta] = ctk.CTkLabel(ficha, text="—", font=v.fuente(14, "bold"),
                                                  text_color=C["texto"], anchor="w")
            self.valores[etiqueta].grid(row=i, column=1, sticky="w")
        self.boton_reservar = v.boton(g, "＋  Nueva reserva para este cliente", self.reservar,
                                      ancho=454)
        self.boton_reservar.grid(row=4, column=0, columnspan=2, sticky="w", pady=(14, 0))
        self.boton_reservar.configure(state="disabled")
        self.avisar("El RUT lleva guion y puede escribirse con o sin puntos.")

    def registrar(self):
        datos = self.validar_campos([
            ("Nombre", self.nombre, como_texto(normalizar_nombre)),
            ("Apellido", self.apellido, como_texto(normalizar_nombre)),
            ("RUT", self.rut, como_texto(normalizar_rut)),
            ("Teléfono", self.telefono, como_texto(normalizar_telefono)),
            ("Correo", self.correo, como_texto(normalizar_correo_cliente))])
        if datos is None:
            return
        cliente = Cliente(datos["Nombre"], datos["Apellido"], datos["RUT"], datos["Teléfono"],
                          datos["Correo"])
        rut = self.rut.get()
        ok, _ = self.ejecutar(lambda: self.ventana.clientes.registrar(cliente), {
            ClienteYaRegistrado: "El cliente ya está registrado. Puedes consultarlo por RUT."})
        self.buscar_rut.delete(0, "end")
        self.buscar_rut.insert(0, rut)
        if ok:
            self.limpiar()
            self.buscar(silencioso=True)
            self.avisar("Cliente registrado correctamente.", "ok")
        else:
            self.buscar(silencioso=True)

    def limpiar(self):
        for campo in (self.nombre, self.apellido, self.rut, self.telefono, self.correo):
            vaciar(campo)
            campo.configure(border_color=C["borde"])

    def buscar(self, silencioso=False):
        datos = self.validar_campos([("RUT", self.buscar_rut, como_texto(normalizar_rut))])
        if datos is None:
            return
        ok, cliente = self.ejecutar(lambda: self.ventana.clientes.buscar_por_rut(datos["RUT"]))
        if not ok:
            return
        self.cliente = cliente
        for etiqueta, atributo in (("Nombre", "nombre"), ("Apellido", "apellido"),
                                   ("Teléfono", "telefono"), ("Correo", "correo")):
            self.valores[etiqueta].configure(text=getattr(cliente, atributo) if cliente else "—")
        self.boton_reservar.configure(state="normal" if cliente else "disabled")
        if not silencioso:
            if cliente is None:
                self.avisar("No se encontró un cliente con ese RUT.", "error")
            else:
                self.avisar("Cliente encontrado.", "ok")

    def reservar(self):
        self.ventana.abrir("Nueva reserva", rut=self.buscar_rut.get())


class VistaNuevaReserva(Seccion):
    """Opción 3 de la consola: cliente, salida, cupos, pago y confirmación final."""

    def __init__(self, padre, v):
        self.remoto = hasattr(v.reservas, "sincronizador")
        super().__init__(padre, v, "Nueva reserva",
                         "1. Cliente   2. Salida y cupos   3. Pago. Nada se guarda hasta confirmar.",
                         ("ID", "Paquete", "Inicio", "Cupos libres", "Precio"),
                         {"ID": 50, "Paquete": 210, "Inicio": 100, "Cupos libres": 100,
                          "Precio": 100}, panel=440)
        self.cliente = self.cotizacion = None
        self.salidas = []
        # El botón final queda fijo al pie del panel: siempre visible aunque el panel se desplace.
        v.boton(self.panel, "Guardar solicitud" if self.remoto else "Confirmar reserva",
                self.confirmar, ancho=392).pack(side="bottom", pady=(8, 16))
        contenido = ctk.CTkScrollableFrame(self.panel, fg_color="transparent",
                                           scrollbar_button_color=C["borde"],
                                           scrollbar_button_hover_color=C["texto_suave"])
        contenido.pack(fill="both", expand=True, padx=4, pady=6)
        f = ctk.CTkFrame(contenido, fg_color="transparent")
        f.pack(fill="x", padx=12, pady=6)
        paso = lambda fila, texto: ctk.CTkLabel(
            f, text=texto, font=v.fuente(15, "bold"), text_color=C["primario"],
            height=22).grid(row=fila, column=0, columnspan=2, sticky="w", pady=(10, 4))
        nota = lambda fila, texto="": ctk.CTkLabel(
            f, text=texto, font=v.fuente(12), text_color=C["texto_suave"], anchor="w",
            justify="left", wraplength=360)
        paso(0, "1. Cliente")
        self.rut = v.entrada(f, 250, "RUT con guion, ej. 12.345.678-5")
        self.rut.grid(row=1, column=0, sticky="w")
        self.rut.bind("<Return>", lambda _e: self.buscar_cliente())
        self.rut.bind("<KeyRelease>", lambda e: e.keysym != "Return" and self.olvidar_cliente())
        v.boton(f, "Buscar", self.buscar_cliente, "secundario", 110).grid(row=1, column=1,
                                                                          sticky="w", padx=(10, 0))
        self.texto_cliente = nota(2, "Busca al cliente por su RUT.")
        self.texto_cliente.grid(row=2, column=0, columnspan=2, sticky="w", pady=(4, 0))

        paso(3, "2. Salida y cupos")
        self.texto_salida = nota(4, "Elige una salida en la tabla.")
        self.texto_salida.grid(row=4, column=0, columnspan=2, sticky="w")
        self.cantidad = v.entrada(f, 250, "Cantidad de cupos")
        self.cantidad.grid(row=5, column=0, sticky="w", pady=(6, 0))
        self.cantidad.bind("<Return>", lambda _e: self.cotizar())
        self.cantidad.bind("<KeyRelease>", lambda e: e.keysym != "Return" and self.olvidar_cotizacion())
        v.boton(f, "Cotizar", self.cotizar, "secundario", 110).grid(row=5, column=1, sticky="w",
                                                                    padx=(10, 0), pady=(6, 0))
        self.texto_cotizacion = nota(6, "Presiona Cotizar para ver el total.")
        self.texto_cotizacion.grid(row=6, column=0, columnspan=2, sticky="w", pady=(4, 0))

        paso(7, "3. Pago")
        self.medio = v.segmentado(f, list(MEDIOS), 370)
        self.medio.grid(row=8, column=0, columnspan=2, sticky="w")
        self.importe = v.campo_grid(f, 9, 0, "Importe del pago completo (CLP, sin puntos)", 250,
                                    columnas=2)
        ctk.CTkLabel(f, text="Movilización (opcional)", font=v.fuente(12, "bold"),
                     text_color=C["texto"], height=20).grid(row=11, column=0, columnspan=2,
                                                            sticky="w", pady=(10, 2))
        self.movilizacion = v.segmentado(f, list(MOVILIZACION), 370)
        self.movilizacion.set("Sin informar")
        self.movilizacion.grid(row=12, column=0, columnspan=2, sticky="w")
        self.observaciones = v.campo_grid(f, 13, 0, "Observaciones (opcional)", 370,
                                          "Máximo 1000 caracteres", columnas=2)

        self.tabla.bind("<<TreeviewSelect>>", lambda _e: self.elegir_salida())
        self.refrescar()
        datos = v.datos_apertura
        if datos.get("rut"):
            self.rut.insert(0, datos["rut"])
            self.buscar_cliente()
        if datos.get("salida"):
            ids = [s.id_salida for s in self.salidas]
            if datos["salida"] in ids:
                i = str(ids.index(datos["salida"]))
                self.tabla.selection_set(i)
                self.tabla.see(i)
                self.elegir_salida()

    # --- Paso 1 --------------------------------------------------------------
    def olvidar_cliente(self):
        if self.cliente is not None:
            self.cliente = None
            self.texto_cliente.configure(text="Busca al cliente por su RUT.",
                                         text_color=C["texto_suave"])

    def buscar_cliente(self):
        datos = self.validar_campos([("RUT", self.rut, como_texto(normalizar_rut))])
        if datos is None:
            return False
        ok, cliente = self.ejecutar(lambda: self.ventana.clientes.buscar_por_rut(datos["RUT"]))
        if not ok:
            return False
        self.cliente = cliente
        if cliente is None:
            self.rut.configure(border_color=C["peligro"])
            self.texto_cliente.configure(text="No se encontró un cliente registrado con ese RUT. "
                                              "Regístralo en Clientes.", text_color=C["peligro"])
            return False
        self.texto_cliente.configure(text=f"✓  {cliente.nombre} {cliente.apellido} · "
                                          f"{cliente.telefono}", text_color=C["exito"])
        return True

    # --- Paso 2 --------------------------------------------------------------
    def refrescar(self, silencioso=False):
        ok, salidas = self.ejecutar(self.ventana.catalogo.listar_salidas_vigentes)
        if ok:
            self.salidas = salidas
            self.mostrar([(s.id_salida, s.paquete, s.inicio, s.cupos_disponibles(),
                           clp(s.precio_clp)) for s in salidas],
                         "No hay salidas disponibles para vender.", silencioso)

    def salida_elegida(self):
        i = self.indice()
        return None if i is None else self.salidas[i]

    def elegir_salida(self):
        s = self.salida_elegida()
        # Volver a elegir la misma salida no obliga a cotizar de nuevo.
        if s is None or self.cotizacion is None or s.id_salida != self.cotizacion.id_salida:
            self.olvidar_cotizacion()
        if s is not None:
            self.texto_salida.configure(text=f"Salida #{s.id_salida} · {s.paquete}\n{s.inicio} "
                                             f"al {s.termino} · {s.lugar}",
                                        text_color=C["texto"])

    def olvidar_cotizacion(self):
        self.cotizacion = None
        self.texto_cotizacion.configure(text="Presiona Cotizar para ver el total.",
                                        text_color=C["texto_suave"])

    def cotizar(self):
        s = self.salida_elegida()
        if s is None:
            self.avisar("Elige una salida en la tabla.", "error")
            return None
        datos = self.validar_campos([("Cantidad de cupos", self.cantidad, entero)])
        if datos is None:
            return None
        reservas = self.ventana.reservas
        try:
            cotizacion = reservas.cotizar(s.id_salida, datos["Cantidad de cupos"])
        except SinCupos as error:
            disponibles = ""
            try:
                disponibles = (f" Cupos disponibles según el registro local: "
                               f"{reservas.cotizar(s.id_salida, 1).cupos_disponibles}.")
            except ErrorAgencia:
                pass
            self.cantidad.configure(border_color=C["peligro"])
            self.avisar(mensaje_error(error) + disponibles + " Reduce la cantidad.", "error")
            return None
        except ErrorAgencia as error:
            self.fallo(error)
            return None
        self.cotizacion = cotizacion
        self.texto_cotizacion.configure(
            text=f"{clp(cotizacion.precio_unit_clp)} por persona · Cupos disponibles: "
                 f"{cotizacion.cupos_disponibles}\nTotal de la reserva: "
                 f"{clp(cotizacion.total_clp)} CLP", text_color=C["seleccion_texto"])
        self.importe.delete(0, "end")
        self.importe.insert(0, str(cotizacion.total_clp))
        self.avisar("Cotización lista. Elige el medio de pago y confirma.", "ok")
        return cotizacion

    # --- Paso 3 --------------------------------------------------------------
    def confirmar(self):
        if self.cliente is None and not self.buscar_cliente():
            return
        if self.cotizacion is None:
            self.avisar("Presiona Cotizar para calcular el total antes de confirmar.", "error")
            return
        medio = MEDIOS.get(self.medio.get())
        if medio is None:
            self.avisar("Selecciona un medio de pago disponible.", "error")
            return
        cotizacion, cliente = self.cotizacion, self.cliente

        def importe(texto):
            monto = entero(texto)
            Pago(monto, medio).validar_importe(cotizacion.total_clp)
            return monto

        datos = self.validar_campos([("Importe", self.importe, importe),
                                     ("Observaciones", self.observaciones,
                                      como_texto(normalizar_observaciones))])
        if datos is None:
            return
        ok, solicitud = self.ejecutar(lambda: SolicitudReserva(
            id_salida=cotizacion.id_salida, id_cliente=cliente.id_cliente,
            cantidad=cotizacion.cantidad, precio_unit_clp=cotizacion.precio_unit_clp,
            pago=Pago(datos["Importe"], medio), observaciones=datos["Observaciones"],
            movilizacion=MOVILIZACION[self.movilizacion.get()]).validada())
        if not ok:
            return
        salida = self.salida_elegida()
        pregunta = ("¿Guardar la solicitud y registrar el pago cuando se confirme?"
                    if self.remoto else "¿Confirmas la reserva y el pago completo?")
        resumen = (f"Cliente: {cliente.nombre} {cliente.apellido}\n"
                   f"Salida: {solicitud.id_salida} · {salida.paquete if salida else ''}\n"
                   f"Cupos solicitados: {solicitud.cantidad}\n"
                   f"Total: {clp(cotizacion.total_clp)} CLP\n"
                   f"Medio de pago: {self.medio.get()}\n\n{pregunta}")
        if not messagebox.askyesno("Resumen de la reserva", resumen, parent=self):
            self.avisar("Operación cancelada. No se registró una venta.")
            return
        ok, reserva = self.ejecutar(lambda: self.ventana.reservas.confirmar(solicitud))
        if not ok:
            self.olvidar_cotizacion()
            return
        if reserva.estado == "pendiente":
            titulo = "Solicitud guardada"
            texto = (f"Referencia: {reserva.codigo}\n\nPendiente de confirmación. Esta referencia "
                     "no garantiza cupos. Consulta «Estado de solicitudes» antes de repetir la "
                     "operación. Mantén la aplicación abierta: se procesará automáticamente.")
            self.avisar(f"Solicitud guardada · Referencia {reserva.codigo}", "ok")
        elif reserva.estado == "requiere_revision":
            titulo = "Reserva no confirmada"
            texto = "No se confirmó la reserva. Consulta su estado y revisa las condiciones."
            self.avisar(texto, "error")
        else:
            titulo = "Reserva confirmada"
            texto = (f"Reserva confirmada correctamente.\n\nCódigo: {reserva.codigo}\n"
                     f"Cupos: {reserva.cantidad_inicial}\nTotal: {clp(reserva.total_clp)} CLP")
            self.avisar(f"Reserva confirmada · Código {reserva.codigo}", "ok")
        messagebox.showinfo(titulo, texto, parent=self)
        self.limpiar()
        self.refrescar(silencioso=True)

    def limpiar(self):
        for campo in (self.rut, self.cantidad, self.importe, self.observaciones):
            vaciar(campo)
        self.olvidar_cliente()
        self.cliente = None
        self.olvidar_cotizacion()
        self.medio.set("")
        self.movilizacion.set("Sin informar")
        self.texto_salida.configure(text="Elige una salida en la tabla.",
                                    text_color=C["texto_suave"])


class VistaModificarReserva(Pantalla):
    """Opción 7 de la consola (solo modo local): corregir observaciones o cancelar cupos."""

    def __init__(self, padre, v):
        super().__init__(padre, v, "Modificar reserva",
                         "Corrige observaciones o cancela cupos a pedido del cliente.")
        self.crear_aviso()
        cuerpo = ctk.CTkFrame(self, fg_color="transparent")
        cuerpo.pack(fill="both", expand=True, pady=(14, 0))
        cuerpo.grid_columnconfigure((0, 1), weight=1, uniform="modificar")
        cuerpo.grid_rowconfigure(1, weight=1)

        caja, f = v.tarjeta(cuerpo, "Reserva", "Busca la reserva por su código para revisarla.")
        caja.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 14))
        self.codigo = v.entrada(f, 420, "Código de reserva VA-…")
        self.codigo.grid(row=2, column=0, sticky="w", pady=(12, 0))
        self.codigo.bind("<Return>", lambda _e: self.buscar())
        v.boton(f, "Buscar", self.buscar, ancho=104).grid(row=2, column=1, sticky="w",
                                                          padx=(10, 0), pady=(12, 0))
        self.resumen = ctk.CTkLabel(f, text="", font=v.fuente(13), text_color=C["texto"],
                                    anchor="w", justify="left", wraplength=940)
        self.resumen.grid(row=3, column=0, columnspan=3, sticky="w", pady=(10, 0))

        caja, g = v.tarjeta(cuerpo, "Corregir observaciones",
                            "Reemplaza el texto actual. Vacío: se borran.")
        caja.grid(row=1, column=0, sticky="nsew", padx=(0, 7))
        self.observaciones = v.campo_grid(g, 2, 0, "Nuevas observaciones", 450,
                                          "Máximo 1000 caracteres")
        v.boton(g, "Guardar observaciones", self.corregir, ancho=220).grid(
            row=4, column=0, sticky="w", pady=(18, 0))

        caja, h = v.tarjeta(cuerpo, "Cancelar cupos",
                            "La parcial se aplica de inmediato. La total requiere aprobación.")
        caja.grid(row=1, column=1, sticky="nsew", padx=(7, 0))
        self.cantidad = v.campo_grid(h, 2, 0, "Cupos a cancelar", 140)
        self.motivo = v.campo_grid(h, 2, 1, "Motivo informado por el cliente", 300)
        v.boton(h, "Solicitar cancelación", self.cancelar, "peligro", 220).grid(
            row=4, column=0, columnspan=2, sticky="w", pady=(18, 0))
        self.avisar("Busca primero la reserva para revisar sus cupos activos.")
        if v.datos_apertura.get("codigo"):
            self.codigo.insert(0, v.datos_apertura["codigo"])
            self.buscar()

    def buscar(self, silencioso=False):
        datos = self.validar_campos([("Código", self.codigo, normalizar_codigo)])
        if datos is None:
            return None
        ok, filas = self.ejecutar(lambda: self.ventana.reservas.buscar(datos["Código"]))
        if not ok:
            return None
        if not filas:
            self.resumen.configure(text="")
            self.avisar("No se encontró la reserva.", "error")
            return None
        f = filas[0]
        texto = (f"{f['paquete']} · Salida {f['id_salida']} del {f['inicio']} al {f['termino']}\n"
                 f"Compra {f['fecha']} · {f['estado']} · Comprados {f['cantidad_inicial']} · "
                 f"Devueltos {f['devueltos']} · Activos {f['activos']} · Pago "
                 f"{clp(f['monto_clp'])} CLP · {f['medio']}")
        if f["pendiente"]:
            texto += "\nCancelación total pendiente: espera la decisión del administrador."
        if f["observaciones"]:
            texto += "\nObservaciones actuales: " + " ".join(f["observaciones"].split())
        self.resumen.configure(text=texto)
        if not silencioso:
            self.observaciones.delete(0, "end")
            self.observaciones.insert(0, f["observaciones"] or "")
            self.avisar("Reserva encontrada.", "ok")
        return datos["Código"]

    def corregir(self):
        datos = self.validar_campos([("Código", self.codigo, normalizar_codigo),
                                     ("Observaciones", self.observaciones,
                                      como_texto(normalizar_observaciones))])
        if datos is None:
            return
        ok, _ = self.ejecutar(lambda: self.ventana.cancelaciones.corregir_observaciones(
            datos["Código"], datos["Observaciones"]))
        if ok:
            self.buscar(silencioso=True)
            self.avisar("Observaciones actualizadas.", "ok")

    def cancelar(self):
        datos = self.validar_campos([("Código", self.codigo, normalizar_codigo),
                                     ("Cupos a cancelar", self.cantidad, entero),
                                     ("Motivo", self.motivo, como_texto(normalizar_observaciones))])
        if datos is None:
            return
        if not messagebox.askyesno(
                "Confirmar", f"¿Confirmas la solicitud del cliente?\n\nReserva: {datos['Código']}"
                f"\nCupos a cancelar: {datos['Cupos a cancelar']}\nMotivo: {datos['Motivo']}\n\n"
                "La cancelación parcial se aplica de inmediato. La total requiere aprobación.",
                parent=self):
            return
        ok, resultado = self.ejecutar(lambda: self.ventana.cancelaciones.cancelar(
            datos["Código"], datos["Cupos a cancelar"], datos["Motivo"]))
        if not ok:
            return
        vaciar(self.cantidad)
        vaciar(self.motivo)
        self.buscar(silencioso=True)
        if resultado is None:
            self.avisar("Solicitud total pendiente. Los cupos se mantienen hasta su aprobación.",
                        "ok")
        else:
            self.avisar(f"Devolución registrada por {clp(resultado.monto_clp)} CLP al medio "
                        f"{resultado.medio}. Cupos activos: {resultado.cupos_activos}.", "ok")


class VistaSolicitudes(Seccion):
    """Opción 4 de la consola (solo vinculado a Supabase): estado de cada solicitud."""

    def __init__(self, padre, v):
        super().__init__(padre, v, "Estado de solicitudes",
                         "Reservas guardadas en este equipo y su confirmación en Supabase.",
                         ("Código", "Estado"), {"Código": 380, "Estado": 420})
        v.boton(self.barra, "⟲  Actualizar", self.refrescar, "secundario", 130).pack(side="right")
        self.refrescar()

    def refrescar(self):
        ok, filas = self.ejecutar(self.ventana.reservas.listar_solicitudes)
        if not ok:
            return
        self.mostrar([(f["codigo"], ESTADOS_SOLICITUD.get(f["estado"], "Estado no disponible"))
                      for f in filas], silencioso=True)
        estado, detalle = self.ventana.reservas.sincronizador.estado_detallado
        texto = AVISOS_SINCRONIZACION.get(estado, "Estado de sincronización no disponible.")
        if detalle:
            texto += f" Motivo: {detalle}"
        if not filas:
            texto = "No tienes solicitudes registradas. " + texto
        tipo = ("ok" if estado in ("al_dia", "listo") else
                "error" if estado in ("requiere_vinculacion", "sin_vincular",
                                      "revisar_configuracion") else "info")
        self.avisar(texto, tipo)


class VistaCancelaciones(Seccion):
    def __init__(self, padre, v):
        super().__init__(padre, v, "Cancelaciones pendientes",
                         "Revisa el motivo antes de decidir. Al aprobar se registra la "
                         "devolución al mismo medio de pago.",
                         ("ID", "Código", "Cupos", "Fecha", "Motivo"),
                         {"ID": 50, "Código": 310, "Cupos": 70, "Fecha": 170, "Motivo": 380})
        v.boton(self.acciones, "✕  Rechazar", lambda: self.resolver(False), "peligro",
                130).pack(side="right")
        v.boton(self.acciones, "✓  Aprobar y devolver", lambda: self.resolver(True), "exito",
                200).pack(side="right", padx=10)
        self.refrescar()

    def refrescar(self):
        self.cargar(self.ventana.cancelaciones.pendientes,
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
        ok, dato = self.ejecutar(
            lambda: self.ventana.cancelaciones.resolver(fila[1], int(fila[0]), aprobar))
        if ok:
            self.refrescar()
            self.avisar(f"Devolución registrada por {clp(dato.monto_clp)} CLP al medio "
                        f"{dato.medio}. Cupos activos: {dato.cupos_activos}."
                        if dato is not None else "Solicitud rechazada. Se mantiene la reserva.",
                        "ok")


class VistaReportes(Seccion):
    def __init__(self, padre, v):
        super().__init__(padre, v, "Reportes", "Por fecha de inicio de la salida.",
                         ("Salida", "Paquete", "Inicio", "Vendidos", "Devueltos", "Activos",
                          "Ocupación", "Pagos", "Devoluciones", "Neto", "Resultado"),
                         {"Salida": 70, "Paquete": 200, "Inicio": 100, "Vendidos": 85,
                          "Devueltos": 90, "Activos": 80, "Ocupación": 95, "Pagos": 100,
                          "Devoluciones": 110, "Neto": 100, "Resultado": 100}, horizontal=True)
        self.desde = v.entrada(self.barra, 150, "Desde AAAA-MM-DD")
        self.hasta = v.entrada(self.barra, 150, "Hasta AAAA-MM-DD")
        for entrada in (self.desde, self.hasta):
            entrada.pack(side="left", padx=(0, 8))
        self.hasta.bind("<Return>", lambda _e: self.consultar())
        v.boton(self.barra, "Consultar", self.consultar, ancho=110).pack(side="left")
        self.avisar("Reporte local: solo incluye las ventas registradas en este equipo.")

    def consultar(self):
        ok, filas = self.ejecutar(lambda: self.ventana.reportes.por_periodo(
            convertir_fecha(self.desde.get().strip()), convertir_fecha(self.hasta.get().strip())))
        if not ok:
            return
        self.mostrar([(f["id_salida"], f["nombre"], f["inicio"], f["vendidos"], f["devueltos"],
                       f"{f['activos']}/{f['cupo_maximo']}", f"{f['ocupacion']:.2f} %",
                       clp(f["pagos"]), clp(f["devoluciones"]), clp(f["neto"]),
                       clp(f["resultado"])) for f in filas])
        if filas:
            self.avisar(f"Total neto {clp(sum(f['neto'] for f in filas))} CLP · Resultado "
                        f"estimado {clp(sum(f['resultado'] for f in filas))} CLP", "ok")


class VistaCuentas(Seccion):
    def __init__(self, padre, v):
        super().__init__(padre, v, "Cuentas del personal",
                         "Selecciona una cuenta para editarla o desactivarla.",
                         ("ID", "Usuario", "Rol", "Estado"),
                         {"ID": 50, "Usuario": 170, "Rol": 150, "Estado": 110}, buscador=True,
                         panel=440, apagar=lambda f: f[3] == "Desactivada")
        self.editando = None
        v.boton(self.acciones, "Desactivar", self.desactivar, "peligro", 110).pack(side="right")
        v.boton(self.acciones, "Editar", self.editar, "secundario", 90).pack(side="right",
                                                                            padx=8)
        formulario = ctk.CTkFrame(self.panel, fg_color="transparent")
        formulario.pack(fill="both", expand=True, padx=20, pady=18)
        self.titulo_form = ctk.CTkLabel(formulario, text="Nueva cuenta",
                                        font=v.fuente(18, "bold"), text_color=C["texto"])
        self.titulo_form.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))
        self.campos = {nombre: v.entrada(formulario, 186) for nombre, _ in CAMPOS}
        self.rol = ctk.CTkOptionMenu(formulario, values=list(ROLES), width=186, height=38,
                                     corner_radius=10, fg_color=C["entrada"],
                                     button_color=C["cabecera"],
                                     button_hover_color=C["superficie_hover"],
                                     text_color=C["texto"], font=v.fuente(13),
                                     dropdown_font=v.fuente(13))
        self.clave = v.entrada(formulario, 186, show="•")
        etiquetas = [texto for _, texto in CAMPOS] + ["Rol", "Contraseña"]
        controles = [*self.campos.values(), self.rol, self.clave]
        # Etiqueta fija sobre cada control: no se borra al escribir.
        for i, (texto, control) in enumerate(zip(etiquetas, controles)):
            fila, columna = 1 + 2 * (i // 2), i % 2
            ctk.CTkLabel(formulario, text=texto, font=v.fuente(12, "bold"),
                         text_color=C["texto"], height=20).grid(row=fila, column=columna,
                                                                 sticky="w", padx=(0, 10))
            control.grid(row=fila + 1, column=columna, sticky="w", padx=(0, 10), pady=(0, 10))
        self.ayuda = ctk.CTkLabel(formulario, text="", font=v.fuente(12),
                                  text_color=C["texto_suave"])
        self.ayuda.grid(row=7, column=0, columnspan=2, sticky="w")
        botones = ctk.CTkFrame(formulario, fg_color="transparent")
        botones.grid(row=8, column=0, columnspan=2, sticky="w", pady=(10, 0))
        self.boton_guardar = v.boton(botones, "Crear cuenta", self.crear_o_guardar, ancho=186)
        self.boton_guardar.pack(side="left")
        v.boton(botones, "Limpiar", self._limpiar, "secundario", 186).pack(side="left",
                                                                           padx=(10, 0))
        self._limpiar()
        self.refrescar()

    def refrescar(self):
        self.cargar(self.ventana.usuarios.listar,
                    lambda u: (u.id_usuario, u.nombre_usuario, u.rol.value.capitalize(),
                               "Activa" if u.activo else "Desactivada"))

    def _datos(self):
        # El servicio normaliza y valida cada campo antes de guardar.
        return DatosCuenta(*(self.campos[nombre].get() for nombre, _ in CAMPOS))

    def _limpiar(self):
        self.editando = None
        for entrada in (*self.campos.values(), self.clave):
            vaciar(entrada)
        self.titulo_form.configure(text="Nueva cuenta")
        self.boton_guardar.configure(text="Crear cuenta")
        self.ayuda.configure(text="Mínimo 8 caracteres, con una letra y un número.")

    def crear_o_guardar(self):
        if self.editando is None:
            self.crear()
        else:
            self.guardar()

    def crear(self):
        ok, _ = self.ejecutar(lambda: self.ventana.usuarios.crear_usuario(
            self._datos(), ROLES[self.rol.get()], self.clave.get()))
        if ok:
            self._limpiar()
            self.refrescar()
            self.avisar("Cuenta creada.", "ok")

    def editar(self):
        fila = self.seleccion()
        if fila is None:
            return
        ok, resultado = self.ejecutar(lambda: self.ventana.usuarios.datos_edicion(int(fila[0])))
        if not ok:
            return
        datos, rol = resultado
        self._limpiar()
        for nombre, _ in CAMPOS:
            self.campos[nombre].insert(0, getattr(datos, nombre))
        if rol in ROLES.values():
            self.rol.set(next(texto for texto, valor in ROLES.items() if valor is rol))
        self.editando = int(fila[0])
        self.titulo_form.configure(text=f"Editar cuenta: {fila[1]}")
        self.boton_guardar.configure(text="Guardar cambios")
        self.ayuda.configure(text="Contraseña vacía: no se cambia.")
        self.avisar(f"Editando {fila[1]}: cambia los datos y pulsa Guardar cambios.")

    def guardar(self):
        ok, _ = self.ejecutar(lambda: self.ventana.usuarios.modificar(
            self.editando, self._datos(), ROLES[self.rol.get()], self.clave.get() or None))
        if ok:
            self._limpiar()
            self.refrescar()
            self.avisar("Cuenta actualizada.", "ok")

    def desactivar(self):
        fila = self.seleccion()
        if fila is None or not messagebox.askyesno(
                "Confirmar", f"¿Desactivar la cuenta {fila[1]}?", parent=self):
            return
        ok, _ = self.ejecutar(lambda: self.ventana.usuarios.desactivar(int(fila[0])))
        if ok:
            self.refrescar()
            self.avisar("Cuenta desactivada.", "ok")


VISTAS = {
    "Cuentas": VistaCuentas,
    "Destinos": vista_destinos,
    "Guías": vista_guias,
    "Paquetes": vista_paquetes,
    "Salidas": vista_salidas,
    "Cancelaciones": VistaCancelaciones,
    "Reportes": VistaReportes,
    "Nueva reserva": VistaNuevaReserva,
    "Clientes": VistaClientes,
    "Salidas disponibles": VistaSalidasDisponibles,
    "Buscar reserva": VistaBuscarReserva,
    "Modificar reserva": VistaModificarReserva,
    "Estado de solicitudes": VistaSolicitudes,
}


# =============================================================================
# Arranque: igual que aplicacion/arranque.py, pero abre esta ventana
# =============================================================================
def arrancar():
    from dotenv import load_dotenv

    from aplicacion.servicio_acceso import ServicioAcceso
    from aplicacion.servicio_catalogo import ServicioCatalogo
    from aplicacion.servicio_clientes import ServicioClientes
    from aplicacion.servicio_reservas import ServicioReservas
    from aplicacion.servicio_usuarios import ServicioUsuarios
    from infraestructura.registro_tecnico import configurar_registros
    from infraestructura.repositorio_sincronizacion import RepositorioSincronizacion
    from infraestructura.seguridad import Seguridad
    from sqlite.conexion_sql import ConexionSQL

    carpeta = Path(__file__).resolve().parent
    configurar_registros(carpeta)
    base = ConexionSQL(carpeta / "datos_locales" / "viajes_aventura.sqlite3")
    seguridad = Seguridad.cargar(carpeta)
    base.inicializar()
    acceso = ServicioAcceso(base)
    usuarios = ServicioUsuarios(acceso, seguridad)
    if not usuarios.revisar_instalacion():
        print("La instalación todavía no está configurada. Utiliza main.py --configurar.")
        return 1
    load_dotenv(carpeta / ".env", interpolate=False)
    clientes = ServicioClientes(acceso, seguridad)
    catalogo = ServicioCatalogo(acceso, seguridad=seguridad)
    remoto = (os.getenv("AVENTURA_SINCRONIZAR") == "1"
              or RepositorioSincronizacion.existe_vinculo(base))
    sincronizador = None
    if remoto:
        from aplicacion.servicio_reservas_remotas import ServicioReservasRemotas
        from infraestructura.conexion_supabase import ConexionSupabase
        from infraestructura.sincronizador_supabase import SincronizadorSupabase
        sincronizador = SincronizadorSupabase(base, seguridad, ConexionSupabase.desde_entorno())
        reservas = ServicioReservasRemotas(acceso, seguridad, sincronizador)
        sincronizador.iniciar()
    else:
        reservas = ServicioReservas(acceso, seguridad)
    try:
        ventana = VentanaC(acceso, usuarios, clientes, reservas, catalogo, seguridad,
                           local=not remoto)
        ventana.mainloop()
    finally:
        acceso.cerrar_sesion()
        if sincronizador is not None:
            sincronizador.detener()
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(arrancar())
    except ErrorAgencia as error:
        print(f"\n[ERROR] {mensaje_error(error)}")
        raise SystemExit(1)
