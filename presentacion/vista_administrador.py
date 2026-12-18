"""Catálogo, salidas, cancelaciones y reportes de administración."""
from dataclasses import replace
from tkinter import messagebox

import customtkinter as ctk

from aplicacion.servicio_cancelaciones import ServicioCancelaciones
from aplicacion.servicio_reportes import ServicioReportes
from dominio.destino import Destino
from dominio.guia import DIAS_SEMANA, Guia
from dominio.salida import Salida
from presentacion.componentes import Vista
from presentacion.formulario_paquete import convertir_fecha, convertir_margen
from presentacion.formularios_ventana import (
    barra_periodo, boton, entero, filtros, formulario, operar_seleccion, periodo)
from presentacion.mensajes import clp


def vista_destinos(padre, ventana):
    v = Vista(padre, ventana, "Destinos", ("ID", "Nombre", "Ubicación", "Entrada CLP", "Estado"))
    servicio = ventana.catalogo

    def editar(nuevo):
        actual = None
        if not nuevo:
            fila = v.seleccion()
            if not fila:
                return
            ok, actual = v.ejecutar(lambda: servicio.obtener_destino(entero(fila[0])))
            if not ok:
                return

        def guardar(datos, _padre):
            destino = Destino(datos["nombre"], datos["descripcion"], datos["ubicacion"],
                              entero(datos["entrada"], 0), datos["estado"] == "Disponible")
            if actual:
                servicio.modificar_destino(actual.id_destino, destino)
                return "Destino actualizado."
            identificador = servicio.registrar_destino(destino)
            return f"Destino registrado con ID {identificador}."

        estados = ["Disponible", "Retirado"]
        if actual and not actual.disponible:
            estados.reverse()
        formulario(v, "Nuevo destino" if nuevo else "Editar destino", [
            ("nombre", "Nombre", actual.nombre if actual else ""),
            ("descripcion", "Descripción", actual.descripcion if actual else ""),
            ("ubicacion", "Ubicación", actual.ubicacion if actual else ""),
            ("entrada", "Entrada en CLP (0 si es gratuita)", actual.entrada_clp if actual else 0),
            ("estado", "Estado", estados)], guardar, seccion="Destinos",
            ayuda="Retirar un destino bloquea nuevas ventas de sus recorridos y conserva las anteriores.")

    boton(v, "Nuevo", lambda: editar(True))
    boton(v, "Editar", lambda: editar(False))
    boton(v, "Retirar", lambda: operar_seleccion(v, "Retirar destino", servicio.retirar_destino, "Destinos"))
    if ventana.local:
        boton(v, "Eliminar", lambda: operar_seleccion(
            v, "Eliminar definitivamente", servicio.eliminar_destino, "Destinos"))
    return v.cargar(lambda: servicio.listar_destinos(solo_disponibles=False),
                    lambda d: (d.id_destino, d.nombre, d.ubicacion, clp(d.entrada_clp),
                               "Disponible" if d.disponible else "Retirado"))


def vista_guias(padre, ventana):
    v = Vista(padre, ventana, "Guías", ("ID", "Nombre", "Teléfono", "Correo", "Días"))

    def guardar(datos, _padre):
        dias = tuple(datos["dias"].split(","))
        guia = Guia(datos["nombre"], datos["telefono"], datos["correo"], dias)
        identificador = ventana.catalogo.registrar_guia(guia)
        return f"Guía registrado con ID {identificador}."

    boton(v, "Registrar guía", lambda: formulario(v, "Nuevo guía", [
        ("nombre", "Nombre completo", ""), ("telefono", "Teléfono", ""),
        ("correo", "Correo", ""), ("dias", "Días habilitados, separados por coma", "")],
        guardar, ayuda="Días admitidos: " + ", ".join(DIAS_SEMANA), seccion="Guías"))
    return v.cargar(ventana.catalogo.listar_guias,
                    lambda g: (g.id_guia, g.nombre, g.telefono, g.correo, ", ".join(g.dias_habilitados)))


def vista_paquetes(padre, ventana):
    v = Vista(padre, ventana, "Paquetes", ("ID", "Nombre", "Destinos", "Estado"))
    servicio = ventana.catalogo

    def editar(nuevo):
        previo = None
        if not nuevo:
            fila = v.seleccion()
            if not fila:
                return
            ok, previo = v.ejecutar(lambda: servicio.obtener_paquete(entero(fila[0])))
            if not ok:
                return
        ok, disponibles = v.ejecutar(servicio.listar_destinos)
        if not ok:
            return
        if not disponibles and not previo:
            v.avisar("Primero registra un destino disponible.")
            return

        def guardar(datos, _padre):
            ids = [entero(item) for item in datos["ids"].split(",")]
            if previo:
                servicio.modificar_paquete(previo.id_paquete, datos["nombre"], datos["descripcion"], ids)
                return "Paquete actualizado."
            identificador = servicio.crear_paquete(datos["nombre"], datos["descripcion"], ids)
            return f"Paquete registrado con ID {identificador}."

        ayuda = "\n".join(f"{d.id_destino} · {d.nombre} · {clp(d.entrada_clp)}" for d in disponibles)
        orden = ", ".join(str(d.id_destino) for d in previo.destinos) if previo else ""
        formulario(v, "Nuevo paquete" if nuevo else "Editar paquete", [
            ("nombre", "Nombre", previo.nombre if previo else ""),
            ("descripcion", "Descripción", previo.descripcion if previo else ""),
            ("ids", "ID de destinos por orden de visita (ej. 2, 1)", orden)],
            guardar, ayuda="Destinos disponibles\n" + ayuda, seccion="Paquetes")

    boton(v, "Nuevo", lambda: editar(True))
    boton(v, "Editar", lambda: editar(False))
    boton(v, "Retirar", lambda: operar_seleccion(v, "Retirar paquete", servicio.retirar_paquete, "Paquetes"))
    if ventana.local:
        boton(v, "Eliminar", lambda: operar_seleccion(
            v, "Eliminar definitivamente", servicio.eliminar_paquete, "Paquetes"))
    return v.cargar(servicio.listar_paquetes,
                    lambda p: (p.id_paquete, p.nombre, ", ".join(d.nombre for d in p.destinos),
                               "Activo" if p.activo else "Retirado"))


def _programar(v, reutilizar):
    servicio = v.ventana.catalogo
    fila = v.seleccion() if reutilizar else None
    if reutilizar and not fila:
        return
    ok, guias = v.ejecutar(servicio.listar_guias)
    if not ok:
        return
    opciones = {f"{g.id_guia} · {g.nombre}": g.id_guia for g in guias}
    if not opciones:
        v.avisar("Registra un guía antes de publicar.")
        return
    campos = [("inicio", "Inicio (AAAA-MM-DD)", ""), ("fin", "Término (AAAA-MM-DD)", "")]
    if reutilizar:
        opciones = {"Conservar guía": None, **opciones}
        campos.append(("guia", "Guía", list(opciones)))
    else:
        ok, lista = v.ejecutar(servicio.listar_paquetes)
        if not ok:
            return
        paquetes = {f"{p.id_paquete} · {p.nombre}": p.id_paquete for p in lista
                    if p.activo and p.destinos and all(d.disponible for d in p.destinos)}
        if not paquetes:
            v.avisar("Se requiere un paquete activo con destinos disponibles.")
            return
        campos.extend([
            ("paquete", "Paquete", list(paquetes)), ("guia", "Guía", list(opciones)),
            ("lugar", "Punto de encuentro", ""), ("cupos", "Cupo máximo", ""),
            ("variable", "Gasto por persona (CLP)", "0"), ("fijo", "Gasto fijo (CLP)", "0"),
            ("previstos", "Pasajeros previstos", ""), ("margen", "Margen de venta (%)", "0")])

    def publicar(datos, padre):
        inicio, fin = convertir_fecha(datos["inicio"]), convertir_fecha(datos["fin"])
        guia = opciones[datos["guia"]]
        if reutilizar:
            if not messagebox.askyesno("Publicar", f"¿Reutilizar {fila[1]} con las tarifas vigentes?",
                                       parent=padre):
                return None
            identificador = servicio.reutilizar_salida(entero(fila[0]), inicio, fin, guia)
        else:
            salida = Salida(inicio, fin, datos["lugar"], entero(datos["cupos"]),
                            entero(datos["variable"], 0), entero(datos["fijo"], 0),
                            entero(datos["previstos"]), convertir_margen(datos["margen"]))
            paquete = servicio.obtener_paquete(paquetes[datos["paquete"]])
            precio = replace(salida, entradas_clp=paquete.calcular_entradas()).calcular_precio()
            if not messagebox.askyesno("Publicar", f"{paquete.nombre}\n{clp(precio)} por persona."
                                       "\n¿Publicar la salida?", parent=padre):
                return None
            identificador = servicio.programar_salida(paquete.id_paquete, guia, salida)
        return f"Salida publicada con ID {identificador}. Revisa el precio en el historial."

    formulario(v, "Reutilizar salida" if reutilizar else "Nueva salida", campos, publicar,
               accion="Revisar y publicar", seccion="Salidas")


def vista_salidas(padre, ventana):
    v = Vista(padre, ventana, "Salidas · historial completo",
              ("ID", "Paquete", "Inicio", "Término", "Vendidos", "Precio CLP", "Estado"))

    def mostrar(filas):
        v.mostrar([(s.id_salida, s.paquete, s.inicio, s.termino,
                    f"{s.cupos_vendidos}/{s.cupo_maximo}", clp(s.precio_clp),
                    s.estado_actual(ventana.catalogo.hoy()).capitalize()) for s in filas])

    def reiniciar():
        ok, filas = v.ejecutar(ventana.catalogo.historial_salidas)
        if ok:
            mostrar(filas)

    boton(v, "Programar salida", lambda: _programar(v, False))
    boton(v, "Reutilizar salida", lambda: _programar(v, True))
    filtros(v, ventana.catalogo.filtrar_salidas, mostrar, reiniciar)
    reiniciar()
    return v

class VistaCancelaciones(Vista):
    def __init__(self, padre, ventana):
        super().__init__(padre, ventana, "Cancelaciones pendientes",
                         ("ID", "Código", "Cupos", "Solicitud", "Inicio", "Plazo", "Motivo"))
        self.servicio = ServicioCancelaciones(ventana.reservas.acceso, ventana.reservas.seguridad)
        self.aprobar = ctk.CTkButton(self.barra, text="Aprobar y devolver", width=160,
                                     command=lambda: self.resolver(True))
        self.rechazar = ctk.CTkButton(self.barra, text="Rechazar", width=160,
                                      command=lambda: self.resolver(False))
        for boton in (self.aprobar, self.rechazar):
            boton.pack(side="left", padx=(0, 8))
        self.tabla.bind("<<TreeviewSelect>>", self._actualizar_acciones)
        self.refrescar()

    def refrescar(self):
        self.cargar(self.servicio.pendientes,
                    lambda c: (c["id_cancelacion"], c["codigo"], c["cantidad"], c["fecha"],
                               c["inicio"], "En plazo" if self.servicio.en_plazo(c["inicio"])
                               else "Fuera de plazo", c["motivo"]))
        self._actualizar_acciones()

    def _actualizar_acciones(self, evento=None):
        seleccion = self.tabla.selection()
        vigente = False
        if seleccion:
            item = seleccion[0]
            vigente = self.servicio.en_plazo(self.tabla.item(item, "values")[4])
            self.tabla.set(item, "Plazo", "En plazo" if vigente else "Fuera de plazo")
            self.avisar("" if vigente else "La salida ya comenzó. Solo puedes rechazar la solicitud.",
                        error=not vigente)
        self.aprobar.configure(state="normal" if vigente else "disabled")
        self.rechazar.configure(state="normal" if seleccion else "disabled")
        return vigente

    def resolver(self, aprobar):
        fila = self.seleccion()
        if fila is None or (aprobar and not self._actualizar_acciones()):
            return
        decision = "aprobar y devolver" if aprobar else "rechazar"
        if not messagebox.askyesno("Confirmar", f"¿Confirmas {decision} la solicitud de "
                                   f"{fila[1]}?", parent=self):
            return
        ok, dato = self.ejecutar(lambda: self.servicio.resolver(fila[1], int(fila[0]), aprobar))
        if ok:
            self.refrescar()
            self.avisar(f"Devolución registrada por {clp(dato.monto_clp)} al medio {dato.medio}. "
                        f"Cupos activos: {dato.cupos_activos}." if dato is not None
                        else "Solicitud rechazada. Se mantiene la reserva.")


class VistaReportes(Vista):
    def __init__(self, padre, ventana):
        super().__init__(padre, ventana, "Reporte por período · fecha de inicio de la salida",
                         ("Salida", "Paquete", "Inicio", "Vendidos", "Devueltos", "Activos",
                          "Ocupación", "Pagos", "Devoluciones", "Neto", "Resultado"))
        self.servicio = ServicioReportes(ventana.reservas.acceso)
        barra_periodo(self, self.consultar)
        self.avisar("Reporte local: solo incluye las ventas registradas en este equipo.")

    def consultar(self):
        ok, filas = self.ejecutar(lambda: self.servicio.por_periodo(*periodo(self)))
        if not ok:
            return
        self.mostrar([(f["id_salida"], f["nombre"], f["inicio"], f["vendidos"], f["devueltos"],
                       f"{f['activos']}/{f['cupo_maximo']}", f"{f['ocupacion']:.2f} %",
                       clp(f["pagos"]), clp(f["devoluciones"]), clp(f["neto"]), clp(f["resultado"])) for f in filas])
        if filas:
            self.avisar(f"Total neto {clp(sum(f['neto'] for f in filas))} · Resultado estimado "
                        f"{clp(sum(f['resultado'] for f in filas))}")


class VistaActividadVendedores(Vista):
    """Ventas de cada vendedor según la fecha de compra (RF24)."""

    def __init__(self, padre, ventana):
        super().__init__(padre, ventana, "Actividad de vendedores · fecha de compra",
                         ("Vendedor", "Reservas", "Vendidos", "Devueltos", "Activos", "Pagos",
                          "Devoluciones", "Neto"))
        self.servicio = ServicioReportes(ventana.reservas.acceso)
        barra_periodo(self, self.consultar)
        self.avisar("Reporte local: solo incluye las ventas registradas en este equipo.")

    def consultar(self):
        ok, filas = self.ejecutar(lambda: self.servicio.por_vendedor(*periodo(self)))
        if not ok:
            return
        self.mostrar([(f"{f['id_vendedor']} · {f['vendedor']}", f["reservas"], f["vendidos"],
                       f["devueltos"], f["activos"], clp(f["pagos"]), clp(f["devoluciones"]),
                       clp(f["neto"])) for f in filas])
        if filas:
            self.avisar(f"Total neto {clp(sum(f['neto'] for f in filas))} · "
                        f"{sum(f['reservas'] for f in filas)} reservas")
