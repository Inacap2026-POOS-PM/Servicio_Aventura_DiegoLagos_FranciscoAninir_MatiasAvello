"""Mi perfil (RF30): datos propios y cambio de contraseña. El servicio valida todo."""
import customtkinter as ctk

from presentacion.componentes import Vista
from presentacion.tema import C


class VistaPerfil(ctk.CTkFrame):
    # Mismo aviso y manejo de errores que el resto de las vistas.
    avisar = Vista.avisar
    ejecutar = Vista.ejecutar

    def __init__(self, padre, ventana):
        super().__init__(padre, fg_color="transparent")
        self.ventana = ventana
        ctk.CTkLabel(self, text="Mi perfil", font=ctk.CTkFont(size=24, weight="bold"),
                     anchor="w").pack(fill="x")
        fila = ctk.CTkFrame(self, fg_color="transparent")
        fila.pack(fill="x", pady=(10, 0))
        datos = ctk.CTkFrame(fila, corner_radius=16, border_width=1)
        datos.pack(side="left", fill="both", expand=True, padx=(0, 7))
        clave = ctk.CTkFrame(fila, corner_radius=16, border_width=1)
        clave.pack(side="left", fill="both", expand=True, padx=(7, 0))
        ctk.CTkLabel(datos, text="Tus datos", font=ctk.CTkFont(size=17, weight="bold")).pack(
            anchor="w", padx=20, pady=(18, 8))
        self.datos = ctk.CTkLabel(datos, text="", justify="left", anchor="w")
        self.datos.pack(fill="x", padx=20, pady=(0, 18))
        ctk.CTkLabel(clave, text="Cambiar contraseña",
                     font=ctk.CTkFont(size=17, weight="bold")).pack(anchor="w", padx=20, pady=(18, 8))
        self.campos = {}
        for nombre, texto in (("actual", "Contraseña actual"), ("nueva", "Nueva contraseña"),
                              ("confirmacion", "Repetir nueva contraseña")):
            ctk.CTkLabel(clave, text=texto, anchor="w").pack(fill="x", padx=20)
            self.campos[nombre] = ctk.CTkEntry(clave, show="*", width=300)
            self.campos[nombre].pack(anchor="w", padx=20, pady=(0, 8))
        ctk.CTkLabel(clave, text="Mínimo 8 caracteres, con una letra y un número. Al guardar se "
                                 "cierra la sesión para entrar con la nueva.",
                     text_color=C["texto_suave"], wraplength=320, justify="left").pack(
            anchor="w", padx=20)
        ctk.CTkButton(clave, text="Guardar contraseña", width=300, command=self.guardar).pack(
            anchor="w", padx=20, pady=(10, 8))
        self.aviso = ctk.CTkLabel(clave, text="", wraplength=320, justify="left", anchor="w")
        self.aviso.pack(fill="x", padx=20, pady=(0, 18))
        self.campos["confirmacion"].bind("<Return>", lambda _evento: self.guardar())
        ok, perfil = self.ejecutar(ventana.usuarios.mi_perfil)
        if ok:
            cuenta, rol = perfil
            self.datos.configure(text=f"Usuario: {cuenta.nombre_usuario}\nRol: {rol.value.capitalize()}\n"
                                      f"Nombre: {cuenta.nombre}\nTeléfono: {cuenta.telefono}\n"
                                      f"Correo: {cuenta.correo}")

    def guardar(self):
        valores = [self.campos[n].get() for n in ("actual", "nueva", "confirmacion")]
        ok, _ = self.ejecutar(lambda: self.ventana.usuarios.cambiar_clave(*valores))
        if ok:
            self.ventana.mostrar_inicio("Contraseña actualizada. Inicia sesión con la nueva.")
        elif self.winfo_exists():  # Si la sesión venció, la vista ya no existe.
            for campo in self.campos.values():
                campo.delete(0, "end")
