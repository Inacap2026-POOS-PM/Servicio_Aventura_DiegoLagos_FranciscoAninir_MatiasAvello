"""Atención del vendedor. La confirmación y los permisos se resuelven en los servicios."""
from tkinter import messagebox

import customtkinter as ctk

from aplicacion.servicio_cancelaciones import ServicioCancelaciones
from aplicacion.servicio_reportes import ServicioReportes
from dominio.cliente import Cliente
from dominio.errores import DatosInvalidos
from dominio.pago import Pago
from dominio.reserva import SolicitudReserva
from presentacion.componentes import Vista
from presentacion.formularios_ventana import (
    barra_periodo, boton, entero, filtros, formulario, periodo, ver_texto)
from presentacion.mensajes import clp

MEDIOS = {"Efectivo": "efectivo", "Débito": "debito", "Crédito": "credito",
          "Transferencia": "transferencia"}


def _cliente(v):
    def registrar(datos, _padre):
        v.ventana.clientes.registrar(Cliente(**datos))
        return "Cliente registrado. Selecciona la salida y pulsa Reservar."

    formulario(v, "Registrar cliente", [
        ("nombre", "Nombre", ""), ("apellido", "Apellido", ""),
        ("rut", "RUT con guion y dígito verificador", ""),
        ("telefono", "Teléfono", ""), ("correo", "Correo", "")], registrar)


def _reservar(v, salida):
    ventana = v.ventana
    detalle = "\n".join(f"{d.nombre} · {clp(d.entrada_clp)}" for d in salida.destinos)
    ayuda = (f"{salida.paquete} · {salida.inicio} · {salida.lugar}\n"
             f"Entradas a tarifa actual\n{detalle}\n"
             f"Entradas incluidas al publicar: {clp(salida.entradas_clp)}\n"
             f"Precio por persona: {clp(salida.precio_clp)} · {salida.cupos_disponibles()} cupos libres.")
    if sum(d.entrada_clp for d in salida.destinos) != salida.entradas_clp:
        ayuda += "\nLas tarifas cambiaron. Se mantiene el precio publicado."
    if not ventana.local:
        ayuda += "\nLa solicitud queda pendiente hasta recibir la confirmación remota."

    def confirmar(datos, padre):
        cliente = ventana.clientes.buscar_por_rut(datos["rut"])
        if cliente is None:
            raise DatosInvalidos("No se encontró la ficha. Revisa el RUT o registra al cliente.")
        cantidad = entero(datos["cantidad"])
        cotizacion = ventana.reservas.cotizar(salida.id_salida, cantidad)
        if cotizacion.precio_unit_clp != salida.precio_clp:
            raise DatosInvalidos("El precio cambió. Vuelve a la lista y actualiza la oferta.")
        pago = Pago(entero(datos["monto"]), MEDIOS[datos["medio"]])
        solicitud = SolicitudReserva(
            salida.id_salida, cliente.id_cliente, cantidad, cotizacion.precio_unit_clp, pago,
            datos["observaciones"], {"Sin indicar": None, "Sí": True, "No": False}[datos["movilidad"]])
        solicitud.validada()
        resumen = (f"{salida.paquete} · {salida.inicio}\n"
                   f"{cantidad} cupos × {clp(cotizacion.precio_unit_clp)}\n"
                   f"Total: {clp(cotizacion.total_clp)} · {datos['medio']}\n")
        pregunta = ("¿Registrar el pago completo y confirmar?" if ventana.local else
                    "¿Enviar la solicitud? Solo la confirmación remota asegura los cupos.")
        if not messagebox.askyesno("Revisar venta", resumen + pregunta, parent=padre):
            return None
        resultado = ventana.reservas.confirmar(solicitud)
        if resultado.estado == "pendiente":
            return (f"Solicitud pendiente · {resultado.codigo}. No garantiza cupos. "
                    "Consulta Solicitudes antes de repetir la operación.")
        if resultado.estado == "requiere_revision":
            return f"Sin confirmar · {resultado.codigo}. Revisa las condiciones de la salida."
        return (f"Reserva confirmada · {resultado.codigo} · {cantidad} cupos · "
                f"Pago completo de {clp(resultado.total_clp)}.")

    formulario(v, "Reservar salida", [
        ("rut", "RUT del cliente registrado", ""), ("cantidad", "Cupos", "1"),
        ("medio", "Medio de pago", list(MEDIOS)),
        ("monto", "Pago completo en pesos sin separadores", ""),
        ("movilidad", "Movilización (opcional)", ["Sin indicar", "Sí", "No"]),
        ("observaciones", "Observaciones (opcional)", "")],
        confirmar, accion="Revisar venta", ayuda=ayuda, seccion="Salidas disponibles",
               precio_unitario=salida.precio_clp)


def _solicitudes(v):
    ok, filas = v.ejecutar(v.ventana.reservas.listar_solicitudes)
    if not ok:
        return
    estados = {"pendiente": "Pendiente", "confirmada": "Confirmada",
               "requiere_revision": "Requiere revisión"}
    consulta = ctk.CTkToplevel(v)
    consulta.title("Últimas solicitudes")
    consulta.geometry("620x420")
    consulta.transient(v.ventana)
    consulta.bind("<Map>", lambda e: consulta.grab_set() if e.widget is consulta else None)
    lista = ctk.CTkScrollableFrame(consulta)
    lista.pack(fill="both", expand=True, padx=10, pady=10)
    if not filas:
        ctk.CTkLabel(lista, text="Sin solicitudes.").pack()
    for f in filas:
        texto = f"{f['fecha']} · {estados.get(f['estado'], 'Por revisar')}\n{f['codigo']}"
        ctk.CTkLabel(lista, text=texto, justify="left").pack(anchor="w", padx=8, pady=6)
    ctk.CTkButton(consulta, text="Cerrar", command=consulta.destroy).pack(pady=8)


def vista_salidas_disponibles(padre, ventana):
    v = Vista(padre, ventana, "Salidas disponibles para vender",
              ("ID", "Paquete", "Inicio", "Término", "Punto de encuentro",
               "Cupos libres", "Precio CLP"))
    salidas = {}

    def mostrar(filas):
        salidas.clear()
        salidas.update({str(s.id_salida): s for s in filas})
        v.mostrar([(s.id_salida, s.paquete, s.inicio, s.termino, s.lugar,
                    s.cupos_disponibles(), clp(s.precio_clp)) for s in filas])

    def reiniciar():
        ok, filas = v.ejecutar(ventana.catalogo.listar_salidas_vigentes)
        if ok:
            mostrar(filas)

    def reservar():
        fila = v.seleccion()
        if fila and str(fila[0]) in salidas:
            _reservar(v, salidas[str(fila[0])])

    boton(v, "Nuevo cliente", lambda: _cliente(v))
    boton(v, "Reservar", reservar)
    if not ventana.local:
        boton(v, "Solicitudes", lambda: _solicitudes(v))
    filtros(v, ventana.catalogo.listar_salidas_vigentes, mostrar, reiniciar, destino_y_precio=True)
    reiniciar()
    return v


class VistaBuscarReserva(Vista):
    def __init__(self, padre, ventana):
        super().__init__(padre, ventana, "Buscar reserva e historial",
                         ("Código", "Compra", "Estado", "Paquete", "Inicio",
                          "Activos", "Devueltos", "Pago CLP", "Cancelación",
                          "Comprados", "Vendedor", "ID paquete", "ID salida"))
        busqueda = ctk.CTkFrame(self.barra, fg_color="transparent")
        busqueda.pack(fill="x")
        filtros_historial = ctk.CTkFrame(self.barra, fg_color="transparent")
        filtros_historial.pack(fill="x", pady=5)
        self._vendedor = ctk.CTkEntry(filtros_historial, width=202, placeholder_text="ID vendedor (opcional)")
        self._paquete = ctk.CTkEntry(filtros_historial, width=202, placeholder_text="ID paquete (opcional)")
        for campo in (self._vendedor, self._paquete):
            campo.pack(side="left", padx=(0, 8))
            campo.bind("<Return>", lambda _evento: self.buscar())
        self.valor = ctk.CTkEntry(busqueda, width=230, placeholder_text="RUT o código VA-…")
        self.valor.pack(side="left")
        self.valor.bind("<Return>", lambda _evento: self.buscar())
        for etiqueta, accion in [("Buscar", self.buscar), ("Detalle", self._detalle),
                                 ("Comprobante", self._comprobante)]:
            ctk.CTkButton(busqueda, text=etiqueta, width=85, command=accion).pack(side="left", padx=4)
        if ventana.local:
            self._servicio = ServicioCancelaciones(ventana.reservas.acceso, ventana.reservas.seguridad)
            self.editar = ctk.CTkButton(busqueda, text="Observaciones", width=112,
                                        command=self._editar, state="disabled")
            self.cancelar = ctk.CTkButton(busqueda, text="Cancelar cupos", width=112,
                                          command=self._cancelar, state="disabled")
            for boton in (self.editar, self.cancelar):
                boton.pack(side="left", padx=4)
            self.tabla.bind("<<TreeviewSelect>>", self._actualizar_acciones)
        self.avisar("Ingresa el RUT con guion o el código de la reserva.")

    def _actualizar_acciones(self, evento=None):
        seleccion = self.tabla.selection()
        motivo = ""
        if seleccion:
            fila = self.tabla.item(seleccion[0], "values")
            if not self._servicio.en_plazo(fila[4]):
                motivo = "La salida ya comenzó. Puedes consultar el detalle y el comprobante."
            elif fila[2] != "confirmada" or int(fila[5]) < 1:
                motivo = "La reserva no tiene cupos activos."
            elif fila[8]:
                motivo = "Hay una cancelación pendiente de aprobación."
            self.avisar(motivo)
        for boton in (self.editar, self.cancelar):
            boton.configure(state="normal" if seleccion and not motivo else "disabled")

    def buscar(self):
        self.tabla.delete(*self.tabla.get_children())
        if self.ventana.local:
            self._actualizar_acciones()

        def consultar():
            vendedor = self._vendedor.get().strip()
            paquete = self._paquete.get().strip()
            return self.ventana.reservas.buscar(self.valor.get(),
                                                entero(vendedor) if vendedor else None,
                                                entero(paquete) if paquete else None)

        ok, filas = self.ejecutar(consultar)
        if ok:
            self.mostrar([(f["codigo"], f["fecha"], f["estado"], f["paquete"], f["inicio"],
                           f["activos"], f["devueltos"], clp(f["monto_clp"]),
                           "Pendiente" if f["pendiente"] else "", f["cantidad_inicial"],
                           f"{f['id_vendedor']} · {f['vendedor']}", f["id_paquete"], f["id_salida"])
                          for f in filas])

    def _actual(self):
        fila = self.seleccion()
        if fila:
            ok, datos = self.ejecutar(lambda: self.ventana.reservas.buscar(fila[0]))
            if ok and datos:
                return datos[0]
            if ok:
                self.avisar("Vuelve a buscar la reserva.")
        return None

    def _detalle(self):
        f = self._actual()
        if f:
            messagebox.showinfo("Detalle", f"{f['codigo']}\n{f['paquete']} · {f['inicio']} a {f['termino']}\n"
                                f"Cupos activos: {f['activos']} · Devueltos: {f['devueltos']}\n"
                                f"Pago original: {clp(f['monto_clp'])} · {f['medio']}\n"
                                f"Observaciones: {f['observaciones'] or 'Sin observaciones'}", parent=self)

    def _comprobante(self):
        """RF29: comprobante interno de la reserva elegida, para ver o guardar en TXT."""
        f = self._actual()
        if f:
            ok, texto = self.ejecutar(lambda: self.ventana.reservas.comprobante(f["codigo"]))
            if ok:
                ver_texto(self, "Comprobante", texto, f"comprobante_{f['codigo']}.txt")

    def _editar(self):
        f = self._actual()
        if not f:
            return

        def guardar(datos, _padre):
            self._servicio.corregir_observaciones(f["codigo"], datos["texto"])
            return "Observaciones guardadas."

        formulario(self, "Editar observaciones", [("texto", "Observaciones", f["observaciones"])],
                   guardar, ayuda=f["codigo"])

    def _cancelar(self):
        f = self._actual()
        if not f:
            return

        def enviar(datos, padre):
            cantidad = entero(datos["cantidad"])
            if cantidad > f["activos"]:
                raise DatosInvalidos("La cantidad supera los cupos activos.")
            importe = clp(f["precio_unit_clp"] * cantidad)
            mensaje = (f"Se solicitará aprobación por {importe}. Los cupos se mantienen mientras esté pendiente."
                       if cantidad == f["activos"] else f"Se liberarán {cantidad} cupos y se devolverán {importe}. "
                       "Si faltan menos de 48 horas para la salida, queda pendiente de aprobación.")
            if not messagebox.askyesno("Confirmar cancelación", mensaje + "\n¿El cliente confirmó?",
                                       parent=padre):
                return None
            resultado = self._servicio.cancelar(f["codigo"], cantidad, datos["motivo"])
            if resultado is None:
                return "Solicitud pendiente de aprobación del administrador. Vuelve a buscar para actualizar."
            return (f"Devolución de {clp(resultado.monto_clp)} por {resultado.medio}. "
                    f"Quedan {resultado.cupos_activos} cupos activos. Actualiza la búsqueda.")

        formulario(self, "Cancelar cupos", [("cantidad", "Cupos a cancelar", "1"),
                   ("motivo", "Motivo de la solicitud", "")], enviar,
                   ayuda=f"{f['codigo']}\nCupos activos: {f['activos']}", accion="Revisar",
                   seccion="Buscar reserva")


def _con_guion(rut):
    """El RUT se guarda sin guion; los servicios lo piden con guion."""
    return f"{rut[:-1]}-{rut[-1]}"


class VistaClientes(Vista):
    """RF26: ficha del cliente, historial de compras y actualización del contacto."""

    def __init__(self, padre, ventana):
        super().__init__(padre, ventana, "Clientes",
                         ("Código", "Compra", "Estado", "Paquete", "Inicio", "Activos", "Pago CLP"))
        self.ficha = None
        self.valor = ctk.CTkEntry(self.barra, width=230, placeholder_text="RUT del cliente")
        self.valor.pack(side="left")
        self.valor.bind("<Return>", lambda _evento: self.buscar())
        for etiqueta, accion in [("Buscar", self.buscar), ("Nuevo cliente", lambda: _cliente(self)),
                                 ("Actualizar contacto", self._contacto)]:
            ctk.CTkButton(self.barra, text=etiqueta, width=120, command=accion).pack(
                side="left", padx=4)
        self.avisar("Busca por RUT, con o sin puntos. El RUT y el nombre no se editan.")

    def buscar(self):
        ok, ficha = self.ejecutar(lambda: self.ventana.clientes.buscar_por_rut(self.valor.get()))
        if not ok:
            return
        self.ficha = ficha
        if ficha is None:
            self.mostrar([])
            self.avisar("No hay un cliente con ese RUT. Usa Nuevo cliente.", error=True)
            return
        rut = _con_guion(ficha.rut)
        ok, filas = self.ejecutar(lambda: self.ventana.reservas.buscar(rut))
        if ok:
            self.mostrar([(f["codigo"], f["fecha"], f["estado"], f["paquete"], f["inicio"],
                           f["activos"], clp(f["monto_clp"])) for f in filas])
            self.avisar(f"{ficha.nombre} {ficha.apellido} · RUT {rut} · {ficha.telefono} · "
                        f"{ficha.correo} · {len(filas)} compras")

    def _contacto(self):
        if self.ficha is None:
            self.avisar("Primero busca al cliente por su RUT.", error=True)
            return
        ficha = self.ficha

        def guardar(datos, _padre):
            nueva = self.ventana.clientes.actualizar_contacto(_con_guion(ficha.rut), datos["telefono"],
                                                             datos["correo"])
            self.ficha = nueva
            return f"Contacto actualizado: {nueva.telefono} · {nueva.correo}."

        formulario(self, "Actualizar contacto", [("telefono", "Teléfono", ficha.telefono),
                                                 ("correo", "Correo", ficha.correo)],
                   guardar, ayuda=f"{ficha.nombre} {ficha.apellido}")


class VistaMisVentas(Vista):
    """Ventas propias por fecha de compra, sin costos internos (RF24)."""

    def __init__(self, padre, ventana):
        super().__init__(padre, ventana, "Mis ventas · fecha de compra",
                         ("Código", "Compra", "Paquete", "Inicio", "Vendidos", "Devueltos",
                          "Activos", "Pago CLP", "Devoluciones", "Neto"))
        self.servicio = ServicioReportes(ventana.reservas.acceso)
        barra_periodo(self, self.consultar)
        self.avisar("Elige un período. Solo ves tus propias ventas.")

    def consultar(self):
        ok, filas = self.ejecutar(lambda: self.servicio.mis_ventas(*periodo(self)))
        if not ok:
            return
        self.mostrar([(f["codigo"], f["fecha"], f["paquete"], f["inicio"], f["vendidos"],
                       f["devueltos"], f["activos"], clp(f["pagos"]), clp(f["devoluciones"]),
                       clp(f["neto"])) for f in filas])
        if filas:
            self.avisar(f"{len(filas)} ventas · {sum(f['activos'] for f in filas)} cupos activos · "
                        f"Total neto {clp(sum(f['neto'] for f in filas))}")
