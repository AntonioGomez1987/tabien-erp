from sqlalchemy import select

from data.database import abrir_sesion
from models.db_models import ClienteDB, SedeDB


def _a_diccionario(sede):
    return {
        "id": sede.id,
        "cliente_id": sede.cliente_id,
        "nombre": sede.nombre,
        "direccion": sede.direccion,
        "telefono": sede.telefono,
    }


def listar_por_cliente(cliente_id):
    with abrir_sesion() as sesion:
        if sesion.get(ClienteDB, int(cliente_id)) is None:
            return None
        registros = sesion.scalars(
            select(SedeDB)
            .where(SedeDB.cliente_id == int(cliente_id))
            .order_by(SedeDB.id)
        ).all()
        return [_a_diccionario(registro) for registro in registros]


def buscar_por_id(sede_id):
    with abrir_sesion() as sesion:
        registro = sesion.get(SedeDB, int(sede_id))
        return _a_diccionario(registro) if registro else None


def crear(cliente_id, datos):
    with abrir_sesion() as sesion:
        cliente = sesion.get(ClienteDB, int(cliente_id))
        if cliente is None:
            return None
        registro = SedeDB(cliente_id=cliente.id, **datos)
        sesion.add(registro)
        sesion.flush()
        return _a_diccionario(registro)


def actualizar(sede_id, datos):
    with abrir_sesion() as sesion:
        registro = sesion.get(SedeDB, int(sede_id))
        if registro is None:
            return None
        for campo, valor in datos.items():
            setattr(registro, campo, valor)
        sesion.flush()
        return _a_diccionario(registro)


def eliminar(sede_id):
    with abrir_sesion() as sesion:
        registro = sesion.get(SedeDB, int(sede_id))
        if registro is None:
            return False
        sesion.delete(registro)
        sesion.flush()
        return True
