"""Inicio de sesión gráfico. Usa el mismo ServicioAcceso que la consola (H03, H13)."""
import customtkinter as ctk

from dominio.errores import ErrorAgencia
from presentacion.mensajes import mensaje_error


class InicioSesion(ctk.CTkFrame):
    def __init__(self, padre, acceso, al_entrar, aviso=""):
        super().__init__(padre, fg_color="transparent")
        self.acceso = acceso
        self.al_entrar = al_entrar
        caja = ctk.CTkFrame(self)
        caja.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(caja, text="SERVICIO AVENTURA",
                     font=ctk.CTkFont(size=20, weight="bold")).pack(padx=40, pady=(24, 0))
        ctk.CTkLabel(caja, text="Ingresa con tu cuenta de la agencia").pack(padx=40, pady=(0, 8))
        self.usuario = ctk.CTkEntry(caja, placeholder_text="Usuario", width=260)
        self.clave = ctk.CTkEntry(caja, placeholder_text="Contraseña", show="*", width=260)
        boton = ctk.CTkButton(caja, text="Entrar", command=self.entrar, width=260)
        self.aviso = ctk.CTkLabel(caja, text=aviso, wraplength=260)
        for parte in (self.usuario, self.clave, boton, self.aviso):
            parte.pack(padx=40, pady=6)
        self.clave.bind("<Return>", lambda _evento: self.entrar())

    def entrar(self):
        try:
            usuario = self.acceso.iniciar_sesion(self.usuario.get(), self.clave.get())
        except ErrorAgencia as error:
            # Mismo aviso para usuario inexistente, clave incorrecta o cuenta bloqueada.
            self.clave.delete(0, "end")
            self.aviso.configure(text=mensaje_error(error))
            return
        self.al_entrar(usuario)
