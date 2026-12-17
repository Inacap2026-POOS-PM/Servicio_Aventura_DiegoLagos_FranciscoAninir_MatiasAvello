"""Inicio de sesión gráfico. Usa el mismo ServicioAcceso que la consola (H03, H13)."""
import customtkinter as ctk

from dominio.errores import ErrorAgencia
from presentacion.mensajes import mensaje_error
from presentacion.tema import C, mezclar


class InicioSesion(ctk.CTkFrame):
    def __init__(self, padre, acceso, al_entrar, aviso=""):
        super().__init__(padre, fg_color="transparent")
        self.acceso = acceso
        self.al_entrar = al_entrar
        tarjeta = ctk.CTkFrame(self, corner_radius=20, border_width=1)
        tarjeta.place(relx=0.5, rely=0.5, anchor="center")
        caja = ctk.CTkFrame(tarjeta, fg_color="transparent")
        caja.pack(padx=40, pady=34)
        logo = ctk.CTkFrame(caja, width=64, height=64, corner_radius=18,
                            fg_color=mezclar(C["primario"], C["superficie"], 0.18))
        logo.pack(pady=(0, 14))
        ctk.CTkLabel(logo, text="⛰", text_color=C["primario"], width=0, height=0,
                     font=ctk.CTkFont(size=30)).place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(caja, text="Viajes Aventura", font=ctk.CTkFont(size=24, weight="bold")).pack()
        ctk.CTkLabel(caja, text="Ingresa con tu cuenta de la agencia",
                     text_color=C["texto_suave"]).pack(pady=(0, 22))
        campos = []
        for texto, show in (("Usuario", None), ("Contraseña", "•")):
            ctk.CTkLabel(caja, text=texto, font=ctk.CTkFont(weight="bold")).pack(
                anchor="w", pady=(0, 4))
            campo = ctk.CTkEntry(caja, width=340, height=42, show=show,
                                 placeholder_text="Tu " + texto.lower())
            campo.pack(pady=(0, 14))
            campos.append(campo)
        self.usuario, self.clave = campos
        # Caja del aviso: se muestra solo cuando hay algo que decir.
        self.caja_aviso = ctk.CTkFrame(caja, corner_radius=10)
        self.icono = ctk.CTkLabel(self.caja_aviso, text="", width=0)
        self.icono.pack(side="left", padx=(12, 6), pady=8, anchor="n")
        self.aviso = ctk.CTkLabel(self.caja_aviso, text="", wraplength=280, justify="left",
                                  anchor="w")
        self.aviso.pack(side="left", padx=(0, 12), pady=8)
        ctk.CTkButton(caja, text="Entrar", command=self.entrar, width=340, height=42,
                      font=ctk.CTkFont(weight="bold")).pack(side="bottom")
        self.usuario.bind("<Return>", lambda _evento: self.clave.focus_set())
        self.clave.bind("<Return>", lambda _evento: self.entrar())
        self.after(100, lambda: self.usuario.winfo_exists() and self.usuario.focus_set())
        if aviso:
            self.avisar(aviso, error=False)

    def avisar(self, texto, error=True):
        color = C["peligro"] if error else C["texto_suave"]
        self.caja_aviso.configure(fg_color=mezclar(color, C["superficie"], 0.14))
        self.icono.configure(text="✕" if error else "ⓘ", text_color=color)
        self.aviso.configure(text=texto, text_color=color)
        self.caja_aviso.pack(fill="x", pady=(0, 16))
        self.clave.configure(border_color=color if error else C["borde"])

    def entrar(self):
        try:
            usuario = self.acceso.iniciar_sesion(self.usuario.get(), self.clave.get())
        except ErrorAgencia as error:
            # Mismo aviso para usuario inexistente, clave incorrecta o cuenta bloqueada.
            self.clave.delete(0, "end")
            self.avisar(mensaje_error(error))
            return
        self.al_entrar(usuario)
