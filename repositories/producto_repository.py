from sqlalchemy import func, select

from data.database import abrir_sesion
from models.db_models import ProductoDB


def listar():
    with abrir_sesion() as sesion:
        registros = sesion.scalars(select(ProductoDB).order_by(ProductoDB.id)).all()
        return [registro.a_diccionario() for registro in registros]


def agregar(producto):
    with abrir_sesion() as sesion:
        registro = ProductoDB(**producto)
        sesion.add(registro)
        sesion.flush()
        return registro.a_diccionario()


def buscar_por_codigo(codigo):
    codigo_buscado = codigo.strip().upper()
    with abrir_sesion() as sesion:
        registro = sesion.scalar(
            select(ProductoDB).where(ProductoDB.codigo == codigo_buscado)
        )
        return registro.a_diccionario() if registro else None


def buscar_por_id(producto_id):
    with abrir_sesion() as sesion:
        registro = sesion.get(ProductoDB, int(producto_id))
        return registro.a_diccionario() if registro else None


def siguiente_id():
    with abrir_sesion() as sesion:
        ultimo_id = sesion.scalar(select(func.max(ProductoDB.id))) or 0
        return ultimo_id + 1
