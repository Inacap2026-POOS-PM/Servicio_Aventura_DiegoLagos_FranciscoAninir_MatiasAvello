"""Diseño negro con naranjo de la ventana (propuesta C). Solo colores y letras, sin reglas."""
import tkinter.font as tkfont

import customtkinter as ctk

C = dict(fondo="#12161C", superficie="#1B2129", superficie_hover="#242C37", borde="#2B3440",
         texto="#E9EEF4", texto_suave="#8E9BAB", primario="#F2B33D", primario_hover="#DDA02A",
         primario_texto="#1D1606", entrada="#151A21", cabecera="#232B35",
         cabecera_texto="#C9D3DE", seleccion="#3B321D", seleccion_texto="#F8D58A",
         fila_par="#1F2630", exito="#34D399", peligro="#F87171")

# Botón gris para acciones secundarias (Cerrar sesión, ← Inicio).
SECUNDARIO = dict(fg_color=C["superficie_hover"], hover_color=C["borde"], text_color=C["texto"])


def mezclar(color, fondo, t):
    """Color intermedio entre color y fondo (t=1 es el color puro)."""
    a = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(fondo[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02x}" for x, y in zip(a, b))


def aplicar_tema():
    """Antes de crear la ventana: todos los controles de customtkinter toman estos colores,
    también los de las vistas y formularios que no definen colores propios."""
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")  # Parte de un tema completo y cambia solo los colores.
    tema = ctk.ThemeManager.theme
    cambios = {
        "CTk": dict(fg_color=C["fondo"]),
        "CTkToplevel": dict(fg_color=C["fondo"]),
        "CTkFrame": dict(fg_color=C["superficie"], top_fg_color=C["superficie_hover"],
                         border_color=C["borde"], corner_radius=12),
        "CTkButton": dict(fg_color=C["primario"], hover_color=C["primario_hover"],
                          text_color=C["primario_texto"], border_color=C["borde"],
                          text_color_disabled=mezclar(C["primario_texto"], C["primario"], 0.5),
                          corner_radius=10),
        "CTkLabel": dict(text_color=C["texto"]),
        "CTkEntry": dict(fg_color=C["entrada"], border_color=C["borde"], text_color=C["texto"],
                         placeholder_text_color=C["texto_suave"], border_width=1,
                         corner_radius=10),
        "CTkOptionMenu": dict(fg_color=C["entrada"], button_color=C["cabecera"],
                              button_hover_color=C["superficie_hover"], text_color=C["texto"],
                              corner_radius=10),
        "CTkScrollbar": dict(button_color=C["borde"], button_hover_color=C["texto_suave"]),
        "CTkScrollableFrame": dict(label_fg_color=C["cabecera"]),
        "DropdownMenu": dict(fg_color=C["superficie"], hover_color=C["superficie_hover"],
                             text_color=C["texto"]),
    }
    for control, valores in cambios.items():
        for clave, valor in valores.items():
            # El tema guarda [claro, oscuro]; se usa el mismo color en los dos.
            tema[control][clave] = [valor, valor] if isinstance(valor, str) else valor


def elegir_fuente():
    """Con la ventana ya creada: usa la primera letra disponible del diseño."""
    disponibles = set(tkfont.families())
    familia = next((f for f in ("Segoe UI", "Inter", "Roboto") if f in disponibles), "Roboto")
    ctk.ThemeManager.theme["CTkFont"]["family"] = familia
    return familia
