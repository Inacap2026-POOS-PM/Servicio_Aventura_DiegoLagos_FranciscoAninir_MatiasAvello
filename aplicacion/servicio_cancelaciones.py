"""Atención en SQLite. Una venta vinculada requiere resolución remota."""
from datetime import date

from dominio.cancelacion import Cancelacion
from dominio.devolucion import Devolucion
from dominio.errores import AccesoDenegado, Conflicto, DatosInvalidos
from dominio.pago import validar_entero_positivo
from dominio.reserva import normalizar_codigo, normalizar_observaciones
from dominio.usuario import Rol
from infraestructura.repositorio_catalogo import RepositorioCatalogo
from infraestructura.repositorio_cancelaciones import RepositorioCancelaciones

# RF23: el vendedor cancela por su cuenta con 48 horas de anticipación. Las salidas guardan
# solo la fecha de inicio, así que 48 horas equivalen a dos días antes de esa fecha.
ANTICIPACION_DIAS = 2


class ServicioCancelaciones:
    def __init__(self, acceso, seguridad, hoy=date.today):
        self.acceso, self.seguridad, self.hoy = acceso, seguridad, hoy
        self.base = acceso.base
        self.repo = RepositorioCancelaciones()

    def _autorizar(self, con, administrador=False):
        usuario = self.acceso.exigir_sesion(con)
        roles = (Rol.ADMINISTRADOR, Rol.SUPERADMINISTRADOR) if administrador else (Rol.VENDEDOR,)
        if usuario.rol not in roles:
            raise AccesoDenegado("Operación no autorizada.")
        if RepositorioCatalogo.tiene_vinculo_remoto(con):
            raise Conflicto("La gestión de cancelaciones solo está disponible en modo local.")
        return usuario.id_usuario

    def en_plazo(self, inicio):
        return inicio > self.hoy().isoformat()

    def verificar_gestion(self, codigo):
        """Comprobación previa para la consola. Al guardar se vuelve a validar."""
        with self.base.transaccion(False) as con:
            self._autorizar(con)
            if self._venta(con, codigo)["pendiente"]:
                raise Conflicto("Hay una cancelación pendiente.")

    def _venta(self, con, codigo):
        fila = self.repo.detalle(con, normalizar_codigo(codigo))
        if not fila or fila["estado"] != "confirmada" or fila["activos"] < 1:
            raise Conflicto("No se encontró una reserva activa.")
        if not self.en_plazo(fila["inicio"]):
            raise Conflicto("La salida ya comenzó.")
        return fila

    def corregir_observaciones(self, codigo, texto):
        with self.base.transaccion() as con:
            vendedor = self._autorizar(con)
            fila = self._venta(con, codigo)
            if fila["pendiente"]:
                raise Conflicto("Hay una cancelación pendiente.")
            dato = normalizar_observaciones(texto)
            self.repo.corregir(con, fila["id_reserva"], vendedor,
                               self.seguridad.cifrar(dato) if dato else None)

    def cancelar(self, codigo, cantidad, motivo):
        """Devuelve el comprobante parcial o None si se requiere aprobación: la total siempre,
        y la parcial cuando faltan menos de 48 horas para la salida (RF23)."""
        with self.base.transaccion() as con:
            vendedor = self._autorizar(con)
            fila = self._venta(con, codigo)
            if fila["pendiente"]:
                raise Conflicto("Ya hay una solicitud pendiente para esta reserva.")
            solicitud = Cancelacion(cantidad, motivo)
            texto = solicitud.validar(fila["activos"])
            total = solicitud.es_total(fila["activos"])
            faltan = (date.fromisoformat(fila["inicio"]) - self.hoy()).days
            revision = total or faltan < ANTICIPACION_DIAS
            identificador = self.repo.cancelaciones.insertar(con, {
                "id_reserva": fila["id_reserva"], "solicitado_por": vendedor,
                "resuelto_por": None if revision else vendedor, "cantidad": cantidad,
                "tipo": "total" if total else "parcial",
                "estado": "pendiente" if revision else "aprobada",
                "motivo_cif": self.seguridad.cifrar(texto),
            })
            if not revision:
                return self._devolver(con, fila, identificador, cantidad)
            return None

    def pendientes(self):
        with self.base.transaccion(False) as con:
            self._autorizar(con, administrador=True)
            return [dict(id_cancelacion=f["id_cancelacion"], codigo=f["codigo"],
                         cantidad=f["cantidad"], fecha=f["fecha"], inicio=f["inicio"],
                         motivo=self.seguridad.descifrar(f["motivo_cif"]))
                    for f in self.repo.pendientes(con)]

    def resolver(self, codigo, identificador, aprobar):
        with self.base.transaccion() as con:
            administrador = self._autorizar(con, administrador=True)
            validar_entero_positivo(identificador)
            if type(aprobar) is not bool:
                raise DatosInvalidos("Selecciona aprobar o rechazar.")
            fila = self.repo.detalle(con, normalizar_codigo(codigo))
            if not fila or fila["pendiente"] != identificador:
                raise Conflicto("La solicitud ya no está pendiente.")
            # Una solicitud creada a tiempo puede resolverse después del inicio.
            if aprobar and not self.en_plazo(fila["inicio"]):
                raise Conflicto(
                    "La salida ya comenzó. Solo puedes rechazar la solicitud."
                )
            solicitud = self.repo.cancelaciones.obtener(con, identificador)
            # Una parcial pendiente aún cabe si no superan los cupos activos; una total los cubre todos.
            cambio = (solicitud["cantidad"] > fila["activos"] if solicitud["tipo"] == "parcial"
                      else solicitud["cantidad"] != fila["activos"])
            if aprobar and (cambio or fila["estado"] != "confirmada"):
                raise Conflicto("La reserva cambió. Revisa la solicitud.")
            estado = "aprobada" if aprobar else "rechazada"
            if self.repo.resolver(con, identificador, estado, administrador) != 1:
                raise Conflicto("La solicitud ya fue resuelta.")
            if aprobar:
                return self._devolver(con, fila, identificador, solicitud["cantidad"])
            return None

    def _devolver(self, con, fila, identificador, cantidad):
        monto = cantidad * fila["precio_unit_clp"]
        restantes = fila["activos"] - cantidad
        if fila["monto_clp"] != fila["cantidad_inicial"] * fila["precio_unit_clp"]:
            raise Conflicto("Revisa el pago original.")
        self.repo.devoluciones.insertar(con, {
            "id_cancelacion": identificador, "id_pago": fila["id_pago"], "monto_clp": monto,
        })
        if restantes == 0:
            self.repo.marcar_cancelada(con, fila["id_reserva"])
        return Devolucion(monto, fila["medio"], restantes)
