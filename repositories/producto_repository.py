from sqlalchemy import func, select

from data.database import abrir_sesion
from models.db_models import LoteInventarioDB, ProduccionDB, ProductoDB


def listar():
    with abrir_sesion() as sesion:
        registros = sesion.scalars(select(ProductoDB).order_by(ProductoDB.id)).all()
        return [registro.a_diccionario() for registro in registros]


def agregar(producto):
    with abrir_sesion() as sesion:
        datos = {campo: valor for campo, valor in producto.items() if campo != "id"}
        registro = ProductoDB(**datos)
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


def actualizar(producto_id, datos):
    with abrir_sesion() as sesion:
        registro = sesion.get(ProductoDB, int(producto_id))
        if registro is None:
            return None
        registro.codigo = datos["codigo"]
        registro.nombre = datos["nombre"]
        registro.precio = datos["precio"]
        registro.dias_vencimiento = datos["dias_vencimiento"]
        sesion.flush()
        return registro.a_diccionario()


def eliminar(producto_id):
    with abrir_sesion() as sesion:
        registro = sesion.get(ProductoDB, int(producto_id))
        if registro is None:
            return False
        sesion.delete(registro)
        return True


def tiene_historial(codigo):
    """Indica si el código aparece en producción o en lotes de inventario."""
    with abrir_sesion() as sesion:
        produccion = sesion.scalar(
            select(ProduccionDB.id).where(ProduccionDB.codigo == codigo).limit(1)
        )
        inventario = sesion.scalar(
            select(LoteInventarioDB.id)
            .where(LoteInventarioDB.codigo == codigo)
            .limit(1)
        )
        return produccion is not None or inventario is not None


def siguiente_id():
    with abrir_sesion() as sesion:
        ultimo_id = sesion.scalar(select(func.max(ProductoDB.id))) or 0
        return ultimo_id + 1
