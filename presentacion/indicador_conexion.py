"""El indicador solo lee el estado en memoria. No abre conexiones."""
from datetime import datetime

ESTILOS = {
    "local": ("Modo local", "#A8B3C4"),
    "sin_vincular": ("Sin vincular", "#FACC15"),
    "comprobando": ("Comprobando…", "#60A5FA"),
    "disponible": ("Supabase responde", "#4ADE80"),
    "enviando": ("Sincronizando…", "#60A5FA"),
    "pendiente": ("Sincronización pendiente", "#FDBA74"),
    "sin_conexion": ("Sin conexión", "#F87171"),
    "no_verificado": ("Sin verificar", "#FACC15"),
    "error": ("Revisar sincronización", "#FACC15"),
    "certificado": ("Revisar certificado", "#FACC15"),
    "configuracion": ("Revisar vinculación", "#FACC15"),
}


def indicador(sincronizador):
    if sincronizador is None:
        return (*ESTILOS["local"], "Los datos se guardan en este equipo.")
    estado, ultima, cantidad, cambios = sincronizador.resumen_conexion()
    hora = (datetime.fromtimestamp(ultima).strftime("%H:%M:%S")
            if ultima is not None else "sin confirmar en esta sesión")
    reservas = cantidad if cantidad is not None else "sin verificar"
    catalogo = {None: "sin verificar", True: "pendientes", False: "confirmados"}[cambios]
    detalle = (f"Último envío confirmado: {hora}\n"
               f"Reservas pendientes: {reservas}\n"
               f"Cuentas y catálogo al último control: {catalogo}")
    return (*ESTILOS[estado], detalle)