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
from infraestructura.repositorio_reservas import RepositorioReservas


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
                or not salida["paquete_activo"] or salida["inicio"] <= self.hoy().isoformat()):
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
        anterior = self.seguridad.descifrar(fila["observaciones_cif"]) if fila["observaciones_cif"] else ""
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