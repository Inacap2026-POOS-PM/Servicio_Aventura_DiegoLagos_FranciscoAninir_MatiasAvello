"""Controles de escritorio compartidos. Las reglas de negocio quedan en los servicios."""
from datetime import date, timedelta
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from dominio.errores import AccesoDenegado, DatosInvalidos, ErrorAgencia
from dominio.pago import MAX_ENTERO_SQLITE
from presentacion.formulario_paquete import convertir_fecha
from presentacion.mensajes import clp, mensaje_error


def entero(texto, minimo=1):
    valor = texto.strip()
    if not valor.isascii() or not valor.isdigit() or len(valor) > 19:
        raise DatosInvalidos("Escribe un número entero sin puntos ni comas.")
    numero = int(valor)
    if not minimo <= numero <= MAX_ENTERO_SQLITE:
        raise DatosInvalidos(f"Ingresa un entero válido desde {minimo}.")
    return numero


def boton(vista, texto, accion, fila=0):
    """Los botones se reparten en filas para no ocultar acciones."""
    banda = getattr(vista, "_banda_" + str(fila), None)
    if banda is None:
        banda = ctk.CTkFrame(vista.barra, fg_color="transparent")
        banda.pack(fill="x", pady=3)
        setattr(vista, "_banda_" + str(fila), banda)
    ctk.CTkButton(banda, text=texto, width=116, command=accion).pack(
        side="left", padx=(0, 6))


def formulario(vista, titulo, campos, guardar, *, ayuda="", accion="Guardar",
               seccion=None, precio_unitario=None):
    """Cada campo contiene clave, etiqueta y valor inicial o una lista de opciones."""
    if not vista.ventana.revisar_sesion():
        return
    dialogo = ctk.CTkToplevel(vista)
    dialogo.title(titulo)
    dialogo.transient(vista.ventana)
    alto = min(670, 275 + 67 * len(campos), dialogo.winfo_screenheight() - 120)
    dialogo.geometry(f"490x{alto}")
    dialogo.minsize(390, 320)
    ctk.CTkLabel(dialogo, text=titulo, font=ctk.CTkFont(size=18, weight="bold")).pack(
        anchor="w", padx=20, pady=(14, 6))
    acciones = ctk.CTkFrame(dialogo, fg_color="transparent")
    acciones.pack(side="bottom", fill="x", padx=16, pady=12)
    aviso = ctk.CTkLabel(dialogo, text="", wraplength=420, justify="left",
                         text_color=("#ab2929", "#ffb7b7"))
    aviso.pack(side="bottom", padx=12)
    cuerpo = ctk.CTkScrollableFrame(dialogo)
    cuerpo.pack(fill="both", expand=True, padx=14)
    if ayuda:
        ctk.CTkLabel(cuerpo, text=ayuda, wraplength=402, justify="left").pack(
            anchor="w", padx=8, pady=8)
    controles = {}
    for clave, etiqueta, inicial in campos:
        ctk.CTkLabel(cuerpo, text=etiqueta, anchor="w").pack(fill="x", padx=8)
        if isinstance(inicial, (list, tuple)):
            control = ctk.CTkOptionMenu(cuerpo, values=list(inicial))
        else:
            control = ctk.CTkEntry(cuerpo)
            control.insert(0, str(inicial))
        control.pack(fill="x", padx=8, pady=(0, 5))
        controles[clave] = control

    if precio_unitario is not None:
        total = ctk.CTkLabel(dialogo, text="", font=ctk.CTkFont(size=15, weight="bold"))
        total.pack(side="bottom", pady=3)

        def actualizar_total(_evento=None):
            try:
                monto = entero(controles["cantidad"].get()) * precio_unitario
                texto = "Total a pagar: " + clp(monto) if monto <= MAX_ENTERO_SQLITE else "Revisa la cantidad."
            except DatosInvalidos:
                texto = "Ingresa la cantidad de cupos."
            total.configure(text=texto)

        controles["cantidad"].bind("<KeyRelease>", actualizar_total)
        actualizar_total()

    def enviar():
        aceptar.configure(state="disabled")
        datos = {clave: control.get().strip() for clave, control in controles.items()}
        try:
            vista.ventana.acceso.actual()
            resultado = guardar(datos, dialogo)
        except AccesoDenegado as error:
            dialogo.destroy()
            vista.avisar(mensaje_error(error))
            vista.ventana.revisar_sesion()
            return
        except ErrorAgencia as error:
            aviso.configure(text=mensaje_error(error))
            aceptar.configure(state="normal")
            return
        if resultado is None:  # El usuario volvió a la edición sin confirmar.
            aceptar.configure(state="normal")
            return
        dialogo.destroy()
        destino = vista.ventana.abrir(seccion) if seccion else vista
        if destino is not None and destino.winfo_exists():
            if seccion and destino.aviso.cget("text") not in ("", "No hay datos para mostrar."):
                resultado += " " + destino.aviso.cget("text")
            destino.avisar(resultado)

    ctk.CTkButton(acciones, text="Volver", width=100, command=dialogo.destroy).pack(side="left")
    aceptar = ctk.CTkButton(acciones, text=accion, command=enviar)
    aceptar.pack(side="right")
    dialogo.bind("<Escape>", lambda evento: dialogo.destroy())
    dialogo.bind("<Map>", lambda e: dialogo.grab_set() if e.widget is dialogo else None)


def filtros(vista, consultar, mostrar, reiniciar, destino_y_precio=False):
    """Mismo filtro de período y cupos para el vendedor y la administración.
    El vendedor además filtra por destino y precio máximo."""
    def aplicar(datos, _padre):
        extra = ()
        if destino_y_precio:
            precio = datos["precio"].strip()
            extra = (datos["destino"], entero(precio) if precio else None)
        filas = consultar(convertir_fecha(datos["desde"]), convertir_fecha(datos["hasta"]),
                          entero(datos["cupos"]), *extra)
        mostrar(filas)
        return f"Salidas disponibles encontradas: {len(filas)}."

    def abrir():
        formulario(vista, "Filtrar salidas", [
            ("desde", "Inicio desde (AAAA-MM-DD)", ""),
            ("hasta", "Inicio hasta (AAAA-MM-DD)", ""),
            ("cupos", "Cupos necesarios", "1")] + ([
            ("destino", "Destino del recorrido (opcional)", ""),
            ("precio", "Precio máximo por persona (opcional)", "")] if destino_y_precio else []),
            aplicar, accion="Aplicar")

    boton(vista, "Filtrar", abrir, 1)
    boton(vista, "Restablecer", reiniciar, 1)


def operar_seleccion(vista, titulo, servicio, seccion):
    fila = vista.seleccion()
    if not fila or not messagebox.askyesno(titulo, f"¿Confirmas la operación sobre {fila[1]}?",
                                           parent=vista):
        return
    correcto, _ = vista.ejecutar(lambda: servicio(entero(fila[0])))
    if correcto:
        vista.ventana.abrir(seccion)


def ver_texto(vista, titulo, texto, archivo):
    """Muestra un texto de solo lectura y permite guardarlo como TXT."""
    dialogo = ctk.CTkToplevel(vista)
    dialogo.title(titulo)
    dialogo.transient(vista.ventana)
    dialogo.geometry("560x520")
    caja = ctk.CTkTextbox(dialogo, wrap="word")
    caja.insert("1.0", texto)
    caja.configure(state="disabled")
    acciones = ctk.CTkFrame(dialogo, fg_color="transparent")
    acciones.pack(side="bottom", fill="x", padx=16, pady=12)
    aviso = ctk.CTkLabel(dialogo, text="", wraplength=500, justify="left")
    aviso.pack(side="bottom", padx=16)
    caja.pack(fill="both", expand=True, padx=16, pady=(16, 4))

    def guardar():
        ruta = filedialog.asksaveasfilename(parent=dialogo, defaultextension=".txt",
                                            initialfile=archivo, filetypes=[("Texto", "*.txt")])
        if not ruta:
            return
        try:
            Path(ruta).write_text(texto, encoding="utf-8")
        except OSError:
            aviso.configure(text="No se pudo guardar el archivo. Elige otra carpeta.")
            return
        aviso.configure(text=f"Guardado en {Path(ruta).name}.")

    ctk.CTkButton(acciones, text="Cerrar", width=100, command=dialogo.destroy).pack(side="left")
    ctk.CTkButton(acciones, text="Guardar TXT", command=guardar).pack(side="right")
    dialogo.bind("<Escape>", lambda _evento: dialogo.destroy())
    return dialogo


def barra_periodo(vista, consultar):
    """Desde, hasta y atajos de día, mes y año para los reportes (RF24)."""
    def elegir(opcion):
        hoy = date.today()
        fin_mes = (hoy.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
        rango = {"Hoy": (hoy, hoy), "Este mes": (hoy.replace(day=1), fin_mes),
                 "Este año": (hoy.replace(month=1, day=1), hoy.replace(month=12, day=31))}.get(opcion)
        if rango:
            for entrada, valor in zip((vista.desde, vista.hasta), rango):
                entrada.delete(0, "end")
                entrada.insert(0, valor.isoformat())
            consultar()

    ctk.CTkOptionMenu(vista.barra, values=["Personalizado", "Hoy", "Este mes", "Este año"],
                      width=140, command=elegir).pack(side="left", padx=(0, 8))
    vista.desde = ctk.CTkEntry(vista.barra, placeholder_text="Desde AAAA-MM-DD", width=150)
    vista.hasta = ctk.CTkEntry(vista.barra, placeholder_text="Hasta AAAA-MM-DD", width=150)
    for entrada in (vista.desde, vista.hasta):
        entrada.pack(side="left", padx=(0, 8))
    vista.hasta.bind("<Return>", lambda _evento: consultar())
    ctk.CTkButton(vista.barra, text="Consultar", width=100, command=consultar).pack(side="left")


def periodo(vista):
    return convertir_fecha(vista.desde.get().strip()), convertir_fecha(vista.hasta.get().strip())
