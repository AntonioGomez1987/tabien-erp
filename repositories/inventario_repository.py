from datetime import datetime

from sqlalchemy import select, update

from data.database import abrir_sesion
from models.db_models import LoteInventarioDB


def _fecha(valor):
    return datetime.strptime(valor, "%d/%m/%Y").date()


def listar():
    with abrir_sesion() as sesion:
        registros = sesion.scalars(
            select(LoteInventarioDB).order_by(LoteInventarioDB.id)
        ).all()
        return [registro.a_diccionario() for registro in registros]


def agregar(entrada_inventario):
    codigo = entrada_inventario["codigo"].strip().upper()
    lote = str(entrada_inventario["lote"]).strip()
    with abrir_sesion() as sesion:
        registro = sesion.scalar(
            select(LoteInventarioDB)
            .where(LoteInventarioDB.codigo == codigo, LoteInventarioDB.lote == lote)
            .with_for_update()
        )
        if registro:
            registro.cantidad += int(entrada_inventario["cantidad"])
        else:
            registro = LoteInventarioDB(
                codigo=codigo,
                cantidad=int(entrada_inventario["cantidad"]),
                lote=lote,
                fecha_fabricacion=_fecha(entrada_inventario["fecha_fabricacion"]),
                fecha_vencimiento=_fecha(entrada_inventario["fecha_vencimiento"]),
            )
            sesion.add(registro)
        sesion.flush()
        return registro.a_diccionario()


def listar_por_codigo(codigo):
    codigo_buscado = codigo.strip().upper()
    with abrir_sesion() as sesion:
        registros = sesion.scalars(
            select(LoteInventarioDB)
            .where(LoteInventarioDB.codigo == codigo_buscado)
            .order_by(LoteInventarioDB.id)
        ).all()
        return [registro.a_diccionario() for registro in registros]


def actualizar_cantidad(lote_id, cantidad):
    with abrir_sesion() as sesion:
        resultado = sesion.execute(
            update(LoteInventarioDB)
            .where(LoteInventarioDB.id == int(lote_id))
            .values(cantidad=int(cantidad))
        )
        if resultado.rowcount != 1:
            raise ValueError(f"No se encontró el lote de inventario con ID {lote_id}.")
