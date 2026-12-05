from datetime import datetime

from sqlalchemy import select

from data.database import abrir_sesion
from models.db_models import ProduccionDB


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
