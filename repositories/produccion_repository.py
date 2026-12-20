from datetime import datetime

from sqlalchemy import select, func

from data.database import abrir_sesion
from models.db_models import ProduccionDB, LoteInventarioDB
from services.excepciones import ConflictoError


def _fecha(valor):
    return datetime.strptime(valor, "%d/%m/%Y").date()


def listar():
    with abrir_sesion() as sesion:
        registros = sesion.scalars(
            select(ProduccionDB).order_by(
                ProduccionDB.fecha_fabricacion, ProduccionDB.id
            )
        ).all()
        return [registro.a_diccionario() for registro in registros]

def buscar_por_id(produccion_id):
    with abrir_sesion() as sesion:
        registro = sesion.get(ProduccionDB, int(produccion_id))
        return registro.a_diccionario() if registro else None


def editar_y_ajustar_inventario(produccion_id, cambios):
    """Edita el registro y su saldo de lote dentro de una sola transacción.

    Solo admite lotes cuya existencia coincide exactamente con la producción
    registrada. El servicio comprueba antes que no haya referencias en pedidos o
    despachos; aquí se vuelve a validar el saldo mientras se bloquean las filas.
    """
    with abrir_sesion() as sesion:
        registro = sesion.scalar(
            select(ProduccionDB)
            .where(ProduccionDB.id == int(produccion_id))
            .with_for_update()
        )
        if registro is None:
            return None

        codigo = registro.codigo.strip().upper()
        lote_anterior = registro.lote
        nuevo_lote = str(cambios["lote"]).strip()

        def total_producido(lote):
            return int(
                sesion.scalar(
                    select(func.coalesce(func.sum(ProduccionDB.cantidad), 0)).where(
                        ProduccionDB.codigo == codigo,
                        ProduccionDB.lote == lote,
                    )
                )
                or 0
            )

        def buscar_lote(lote):
            return sesion.scalar(
                select(LoteInventarioDB)
                .where(LoteInventarioDB.codigo == codigo, LoteInventarioDB.lote == lote)
                .with_for_update()
            )

        cantidad_anterior = int(registro.cantidad)
        cantidad_nueva = int(cambios["cantidad"])
        fila_origen = buscar_lote(lote_anterior)
        total_origen = total_producido(lote_anterior)
        if fila_origen is None or int(fila_origen.cantidad) != total_origen:
            raise ConflictoError(
                "No se puede editar esta producción porque el saldo del lote ya cambió. "
                "Usa un ajuste de inventario para corregir el saldo."
            )

        if lote_anterior == nuevo_lote:
            fila_origen.cantidad += cantidad_nueva - cantidad_anterior
        else:
            cantidad_restante_origen = total_origen - cantidad_anterior
            if cantidad_restante_origen < 0:
                raise ConflictoError("El lote tiene un saldo inconsistente con producción.")

            if cantidad_restante_origen:
                fila_origen.cantidad = cantidad_restante_origen
            else:
                sesion.delete(fila_origen)

            fila_destino = buscar_lote(nuevo_lote)
            total_destino = total_producido(nuevo_lote)
            if total_destino:
                if fila_destino is None or int(fila_destino.cantidad) != total_destino:
                    raise ConflictoError(
                        "No se puede combinar con la fecha seleccionada: el saldo de "
                        "ese lote ya tuvo movimientos."
                    )
                fila_destino.cantidad += cantidad_nueva
            elif fila_destino is None:
                fila_destino = LoteInventarioDB(
                    codigo=codigo,
                    cantidad=cantidad_nueva,
                    lote=nuevo_lote,
                    fecha_fabricacion=cambios["fecha_fabricacion"],
                    fecha_vencimiento=cambios["fecha_vencimiento"],
                )
                sesion.add(fila_destino)
            elif int(fila_destino.cantidad) == 0:
                fila_destino.cantidad = cantidad_nueva
                fila_destino.fecha_fabricacion = cambios["fecha_fabricacion"]
                fila_destino.fecha_vencimiento = cambios["fecha_vencimiento"]
            else:
                raise ConflictoError(
                    "No se puede usar la fecha seleccionada: ya existe inventario "
                    "sin producción asociada a ese lote."
                )

        registro.orden = str(cambios["orden"]).strip()
        registro.cantidad = cantidad_nueva
        registro.fecha_fabricacion = cambios["fecha_fabricacion"]
        registro.lote = nuevo_lote
        registro.fecha_vencimiento = cambios["fecha_vencimiento"]
        registro.valor_lote = int(cambios["valor_lote"])
        sesion.flush()
        return registro.a_diccionario()

def agregar(produccion):
    registro = ProduccionDB(
        orden=produccion.get("orden", ""),
        codigo=produccion["codigo"].strip().upper(),
        nombre=produccion["nombre"],
        cantidad=int(produccion["cantidad"]),
        fecha_fabricacion=_fecha(produccion["fecha_fabricacion"]),
        lote=produccion["lote"],
        fecha_vencimiento=_fecha(produccion["fecha_vencimiento"]),
        valor_lote=int(produccion["valor_lote"]),
    )
    with abrir_sesion() as sesion:
        sesion.add(registro)
        sesion.flush()
        return registro.a_diccionario()
