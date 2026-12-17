"""Confirmación local: reserva, pago y evento pendiente en una transacción."""

import json
from datetime import date, datetime, timezone

from dominio.errores import AccesoDenegado, Conflicto, DatosInvalidos
from dominio.pago import validar_entero_positivo
from dominio.reserva import (
    Cotizacion, PrecioActualizado, Reserva, SalidaNoDisponible,
    SinCupos, SolicitudReserva,
)
from dominio.usuario import Rol
from dominio.cliente import normalizar_rut
from dominio.reserva import normalizar_codigo
from infraestructura.repositorio_reservas import RepositorioReservas


MEDIOS_PAGO = {"efectivo": "Efectivo", "debito": "Débito", "credito": "Crédito",
               "transferencia": "Transferencia"}


def _pesos(valor):
    return f"${valor:,} CLP".replace(",", ".")


def texto_comprobante(fila, nombre, destinos, cancelaciones):
    """Comprobante interno en texto plano (RF29, RN13). No es un documento tributario."""
    activos = fila["cantidad_inicial"] - sum(c["cantidad"] for c in cancelaciones)
    lineas = [
        "VIAJES AVENTURA · COMPROBANTE INTERNO (no tributario)",
        "",
        f"Código: {fila['codigo']}",
        f"Fecha de compra: {fila['fecha']}",
        f"Cliente: {nombre}",
        f"Paquete: {fila['paquete']}",
        f"Recorrido: {' → '.join(destinos)}",
        f"Fechas: {fila['inicio']} a {fila['termino']}",
        f"Punto de encuentro: {fila['lugar']}",
        f"Pasajeros: {fila['cantidad_inicial']} comprados · {activos} activos",
        f"Precio contratado por persona: {_pesos(fila['precio_unit_clp'])}",
        f"Pago: {_pesos(fila['monto_clp'])} · {MEDIOS_PAGO.get(fila['medio'], fila['medio'])}",
        f"Estado: {fila['estado']}",
    ]
    if cancelaciones:
        lineas += ["", "Cancelaciones aprobadas y devoluciones registradas:"]
        for c in cancelaciones:
            devolucion = (f" · devolución {_pesos(c['monto_clp'])} el {c['fecha_devolucion']}"
                          if c["monto_clp"] is not None else "")
            lineas.append(f"- {c['fecha']} · {c['tipo']} · {c['cantidad']} cupos{devolucion}")
    return "\n".join(lineas) + "\n"


class ServicioReservas:
    def __init__(self, acceso, seguridad, hoy=date.today):
        self.acceso = acceso
        self.base = acceso.base
        self.seguridad = seguridad
        self.hoy = hoy
        self.repo = RepositorioReservas()

    def _autorizar(self, con):
        usuario = self.acceso.exigir_sesion(con)
        if usuario.rol is not Rol.VENDEDOR:
            raise AccesoDenegado("La cuenta no tiene permiso para registrar reservas.")
        return usuario.id_usuario

    def _cotizar(self, con, id_salida, cantidad):
        validar_entero_positivo(id_salida)
        validar_entero_positivo(cantidad)
        salida = self.repo.salida(con, id_salida)
        if (salida is None or salida["estado"] != "publicada"
                or not salida["paquete_activo"]
                or not salida["recorrido_disponible"]
                or salida["inicio"] <= self.hoy().isoformat()):
            raise SalidaNoDisponible("La salida ya no está disponible para reservar.")
        libres = salida["cupo_maximo"] - self.repo.cupos_vendidos(con, id_salida)
        if cantidad > libres:
            raise SinCupos("No hay cupos suficientes para completar la reserva.")
        validar_entero_positivo(salida["precio_clp"])
        validar_entero_positivo(cantidad * salida["precio_clp"])
        return Cotizacion(id_salida, cantidad, salida["precio_clp"], libres)

    def cotizar(self, id_salida, cantidad):
        """Consultar no bloquea ni asigna cupos; confirmar vuelve a comprobarlos."""
        with self.base.transaccion(escritura=False) as con:
            self._autorizar(con)
            return self._cotizar(con, id_salida, cantidad)

    @staticmethod
    def _comprobante(fila):
        return Reserva(**{campo: fila[campo] for campo in Reserva.__dataclass_fields__})

    def _comprobar_repeticion(self, fila, solicitud, vendedor):
        esperados = {
            "id_salida": solicitud.id_salida,
            "id_cliente": solicitud.id_cliente,
            "id_vendedor": vendedor,
            "cantidad_inicial": solicitud.cantidad,
            "precio_unit_clp": solicitud.precio_unit_clp,
            "monto_clp": solicitud.pago.monto_clp,
            "medio": solicitud.pago.medio,
            "movilizacion": solicitud.movilizacion,
        }
        if any(fila[campo] != valor for campo, valor in esperados.items()):
            raise Conflicto("No se pudo confirmar la operación. Revisa la reserva existente.")
        # Una corrección posterior no cambia el contenido de la venta original.
        original = fila["observaciones_cif"]
        if fila["evento_original"] is not None:
            try:
                original = json.loads(fila["evento_original"])["reserva"]["observaciones_cif"]
            except (KeyError, TypeError, json.JSONDecodeError) as error:
                raise Conflicto("No se pudo comprobar la reserva original.") from error
        anterior = self.seguridad.descifrar(original) if original else ""
        if anterior != solicitud.observaciones:
            raise Conflicto("No se pudo confirmar la operación. Revisa la reserva existente.")

    def confirmar(self, solicitud: SolicitudReserva) -> Reserva:
        # BEGIN IMMEDIATE se ejecuta antes de leer los cupos.
        with self.base.transaccion() as con:
            vendedor = self._autorizar(con)
            if not isinstance(solicitud, SolicitudReserva):
                raise DatosInvalidos("Completa los datos de la reserva.")
            datos = solicitud.validada()
            anterior = self.repo.por_codigo(con, datos.codigo)
            if anterior is not None:
                # Un reintento de la misma operación no crea otra venta ni otro pago.
                self._comprobar_repeticion(anterior, datos, vendedor)
                resultado = self._comprobante(anterior)
            else:
                if not self.repo.cliente_existe(con, datos.id_cliente):
                    raise DatosInvalidos("Selecciona un cliente registrado.")
                cotizacion = self._cotizar(con, datos.id_salida, datos.cantidad)
                if datos.precio_unit_clp != cotizacion.precio_unit_clp:
                    raise PrecioActualizado("El precio cambió. Consulta el total antes de confirmar.")
                datos.pago.validar_importe(cotizacion.total_clp)
                fecha = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
                reserva = {
                    "id_salida": datos.id_salida,
                    "id_cliente": datos.id_cliente,
                    "id_vendedor": vendedor,
                    "codigo": datos.codigo,
                    "cantidad_inicial": datos.cantidad,
                    "precio_unit_clp": cotizacion.precio_unit_clp,
                    "fecha": fecha,
                    "estado": "confirmada",
                    "observaciones_cif": self.seguridad.cifrar(datos.observaciones) if datos.observaciones else None,
                    "movilizacion": datos.movilizacion,
                }
                identificador = self.repo.reservas.insertar(con, reserva)
                reserva["id_reserva"] = identificador
                pago = {
                    "id_reserva": identificador,
                    "monto_clp": cotizacion.total_clp,
                    "medio": datos.pago.medio,
                    "fecha": fecha,
                }
                pago["id_pago"] = self.repo.pagos.insertar(con, pago)
                self.repo.operaciones.insertar(con, {
                    "id_evento": datos.codigo,
                    "tipo": "reserva_confirmada",
                    "datos_json": json.dumps({"version": 1, "reserva": reserva, "pago": pago}),
                    "fecha": fecha,
                })
                resultado = self._comprobante(reserva)
        # Solo se entrega el comprobante después de un commit satisfactorio.
        return resultado

    def comprobante(self, codigo):
        """Texto del comprobante de una reserva confirmada. Las solicitudes pendientes
        no son reservas todavía, así que no tienen comprobante."""
        with self.base.transaccion(False) as con:
            self._autorizar(con)
            datos = self.repo.comprobante(con, normalizar_codigo(codigo))
            if datos is None:
                raise DatosInvalidos("No se encontró la reserva. Revisa el código.")
            fila, destinos, cancelaciones = datos
            nombre = f"{self.seguridad.descifrar(fila['nombre_cif'])} {self.seguridad.descifrar(fila['apellido_cif'])}"
        return texto_comprobante(fila, nombre, destinos, cancelaciones)

    def buscar(self, valor, vendedor=None, paquete=None):
        """Buscar por código o índice HMAC del RUT, sin revelar el contacto."""
        with self.base.transaccion(False) as con:
            self._autorizar(con)
            for filtro in (vendedor, paquete):
                if filtro is not None:
                    validar_entero_positivo(filtro)
            if not isinstance(valor, str):
                raise DatosInvalidos("Ingresa el RUT o el código.")
            texto = valor.strip().upper()
            codigo = indice = None
            if texto.startswith("VA-"):
                codigo = normalizar_codigo(texto)
            else:
                indice = self.seguridad.indice("rut", normalizar_rut(texto))
            historial = []
            for fila in self.repo.historial(con, codigo, indice, vendedor, paquete):
                item = dict(fila)
                item["activos"] = item["cantidad_inicial"] - item["devueltos"]
                cifrado = item.pop("observaciones_cif")
                item["observaciones"] = self.seguridad.descifrar(cifrado) if cifrado else ""
                historial.append(item)
            return historial
