"""Vista del superadministrador: listar, crear, modificar y desactivar cuentas (H02)."""
from tkinter import messagebox

import customtkinter as ctk

from dominio.errores import DatosInvalidos
from dominio.usuario import DatosCuenta, Rol
from presentacion.componentes import Vista

ROLES = {"Vendedor": Rol.VENDEDOR, "Administrador": Rol.ADMINISTRADOR}
CAMPOS = (("nombre_usuario", "Usuario"), ("nombre", "Nombre completo"),
          ("telefono", "Teléfono (+569…)"), ("correo", "Correo"))


class VistaCuentas(Vista):
    def __init__(self, padre, ventana):
        super().__init__(padre, ventana, "Cuentas del personal", ("ID", "Usuario", "Rol", "Estado"))
        self.usuarios = ventana.usuarios
        self.editando = None
        self.campos = {nombre: ctk.CTkEntry(self.barra, width=165) for nombre, _ in CAMPOS}
        self.rol = ctk.CTkOptionMenu(self.barra, values=list(ROLES), width=165)
        self.clave = ctk.CTkEntry(self.barra, show="*", width=165)
        self.confirmacion = ctk.CTkEntry(self.barra, show="*", width=165)
        etiquetas = [texto for _, texto in CAMPOS] + ["Rol", "Contraseña (vacía: no cambia)", "Repetir contraseña"]
        controles = [*self.campos.values(), self.rol, self.clave, self.confirmacion]
        # Etiqueta fija sobre cada control: a diferencia del texto de ayuda, no se borra al escribir.
        for i, (texto, control) in enumerate(zip(etiquetas, controles)):
            fila, columna = 2 * (i // 4), i % 4
            ctk.CTkLabel(self.barra, text=texto).grid(row=fila, column=columna, sticky="w", padx=(0, 8))
            control.grid(row=fila + 1, column=columna, padx=(0, 8), pady=(0, 6))
        botones = (("Crear cuenta", self.crear), ("Editar seleccionada", self.editar),
                   ("Guardar cambios", self.guardar), ("Desactivar", self.desactivar))
        for i, (texto, accion) in enumerate(botones):
            ctk.CTkButton(self.barra, text=texto, width=150, command=accion).grid(
                row=4, column=i, padx=(0, 8), pady=4)
        self.refrescar()

    def refrescar(self):
        self.cargar(self.usuarios.listar,
                    lambda u: (u.id_usuario, u.nombre_usuario, u.rol.value,
                               "Activa" if u.activo else "Desactivada"))

    def _datos(self):
        if self.clave.get() != self.confirmacion.get():
            raise DatosInvalidos("Las contraseñas no coinciden.")
        # El servicio normaliza y valida cada campo antes de guardar.
        return DatosCuenta(*(self.campos[nombre].get() for nombre, _ in CAMPOS))

    def _limpiar(self):
        self.editando = None
        for entrada in (*self.campos.values(), self.clave, self.confirmacion):
            entrada.delete(0, "end")

    def crear(self):
        ok, _ = self.ejecutar(lambda: self.usuarios.crear_usuario(
            self._datos(), ROLES[self.rol.get()], self.clave.get()))
        if ok:
            self._limpiar()
            self.refrescar()
            self.avisar("Cuenta creada.")

    def editar(self):
        fila = self.seleccion()
        if fila is None:
            return
        ok, resultado = self.ejecutar(lambda: self.usuarios.datos_edicion(int(fila[0])))
        if not ok:
            return
        datos, rol = resultado
        self._limpiar()
        for nombre, _ in CAMPOS:
            self.campos[nombre].insert(0, getattr(datos, nombre))
        self.rol.set(next(texto for texto, valor in ROLES.items() if valor is rol))
        self.editando = int(fila[0])
        self.avisar(f"Editando la cuenta {fila[1]}. Cambia los datos y pulsa Guardar cambios.")

    def guardar(self):
        if self.editando is None:
            self.avisar("Primero selecciona una cuenta y pulsa Editar seleccionada.")
            return
        ok, _ = self.ejecutar(lambda: self.usuarios.modificar(
            self.editando, self._datos(), ROLES[self.rol.get()], self.clave.get() or None))
        if ok:
            self._limpiar()
            self.refrescar()
            self.avisar("Cuenta actualizada.")

    def desactivar(self):
        fila = self.seleccion()
        if fila is None or not messagebox.askyesno(
                "Confirmar", f"¿Desactivar la cuenta {fila[1]}?", parent=self):
            return
        ok, _ = self.ejecutar(lambda: self.usuarios.desactivar(int(fila[0])))
        if ok:
            self.refrescar()
            self.avisar("Cuenta desactivada.")
