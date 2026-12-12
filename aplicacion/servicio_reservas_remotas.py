"""Reserva pendiente local; solo Supabase puede confirmar en modo sincronizado."""

import json
from dataclasses import dataclass

from aplicacion.servicio_reservas import ServicioReservas
from dominio.errores import Configuracion, Conflicto, DatosInvalidos
from dominio.reserva import PrecioActualizado, SolicitudReserva


@dataclass(frozen=True)
class ResultadoSolicitud:
    codigo: str
    estado: str
    cantidad_inicial: int
    total_clp: int


class ServicioReservasRemotas(ServicioReservas):
    def __init__(self, acceso, seguridad, sincronizador):
        super().__init__(acceso, seguridad)
        self.sincronizador = sincronizador

    def confirmar(self, solicitud):
        with self.base.transaccion() as con:
            vendedor = self._autorizar(con)
            if not self.sincronizador.repo.configuracion(con)["vinculada"]:
                raise Configuracion("El responsable debe vincular primero la sincronización.")
            if not isinstance(solicitud, SolicitudReserva):
                raise DatosInvalidos("Completa los datos de la reserva.")
            datos = solicitud.validada()
            anterior = self.sincronizador.repo.solicitud(con, datos.codigo)
            if anterior is not None:
                guardado = self.sincronizador._json(self.seguridad.descifrar(anterior["solicitud_cif"]))
                comparables = {"id_salida": datos.id_salida, "id_cliente": datos.id_cliente,
                    "id_vendedor": vendedor, "cantidad": datos.cantidad, "precio_unit_clp": datos.precio_unit_clp,
                    "monto_clp": datos.pago.monto_clp, "medio": datos.pago.medio, "movilizacion": datos.movilizacion}
                observaciones = self.seguridad.descifrar(guardado["observaciones_cif"]) if guardado["observaciones_cif"] else ""
                if any(guardado.get(k) != v for k, v in comparables.items()) or observaciones != datos.observaciones:
                    raise Conflicto("La solicitud no coincide con la operación guardada.")
            else:
                if not self.repo.cliente_existe(con, datos.id_cliente):
                    raise DatosInvalidos("Selecciona un cliente registrado.")
                cotizacion = self._cotizar(con, datos.id_salida, datos.cantidad)
                if cotizacion.precio_unit_clp != datos.precio_unit_clp:
                    raise PrecioActualizado("El precio cambió. Consulta nuevamente.")
                payload = {"codigo": datos.codigo, "id_salida": datos.id_salida, "id_cliente": datos.id_cliente,
                    "id_vendedor": vendedor, "cantidad": datos.cantidad, "precio_unit_clp": datos.precio_unit_clp,
                    "monto_clp": datos.pago.monto_clp, "medio": datos.pago.medio,
                    "movilizacion": None if datos.movilizacion is None else int(datos.movilizacion),
                    "observaciones_cif": self.seguridad.cifrar(datos.observaciones) if datos.observaciones else None}
                self.sincronizador.repo.insertar(con, datos.codigo, vendedor, datos.id_cliente,
                    datos.id_salida, self.seguridad.cifrar(json.dumps(payload)))
        # El hilo enviará la solicitud. La UI no espera peticiones de red.
        with self.base.transaccion(False) as con:
            estado = self.sincronizador.repo.solicitud(con, datos.codigo)["estado"]
        return ResultadoSolicitud(datos.codigo, estado, datos.cantidad, datos.pago.monto_clp)

    def listar_solicitudes(self):
        with self.base.transaccion(False) as con:
            vendedor = self._autorizar(con)
            return [dict(fila) for fila in self.sincronizador.repo.por_vendedor(con, vendedor)]