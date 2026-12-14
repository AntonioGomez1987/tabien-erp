from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from data.database import abrir_sesion
from models.db_models import ClienteDB, SedeDB


def listar():
    with abrir_sesion() as sesion:
        registros = sesion.scalars(
            select(ClienteDB)
            .options(selectinload(ClienteDB.sedes))
            .order_by(ClienteDB.id)
        ).all()
        return [registro.a_diccionario() for registro in registros]


def agregar(cliente):
    registro = ClienteDB(
        razon_social=cliente["razon_social"],
        nit=cliente["nit"],
        telefono=cliente.get("telefono", ""),
        correo=cliente.get("correo", ""),
        nombre_contacto=cliente.get("nombre_contacto", ""),
        sedes=[
            SedeDB(
                nombre=sede["nombre"],
                direccion=sede.get("direccion", ""),
                telefono=sede.get("telefono", ""),
            )
            for sede in cliente.get("sedes", [])
        ],
    )
    with abrir_sesion() as sesion:
        sesion.add(registro)
        sesion.flush()
        return registro.a_diccionario()


def siguiente_id():
    with abrir_sesion() as sesion:
        ultimo_id = sesion.scalar(select(func.max(ClienteDB.id))) or 0
        return ultimo_id + 1


def buscar_por_id(cliente_id):
    with abrir_sesion() as sesion:
        registro = sesion.scalar(
            select(ClienteDB)
            .options(selectinload(ClienteDB.sedes))
            .where(ClienteDB.id == int(cliente_id))
        )
        return registro.a_diccionario() if registro else None


def buscar_por_nit(nit):
    nit_buscado = nit.strip().casefold()
    if not nit_buscado:
        return None
    with abrir_sesion() as sesion:
        registro = sesion.scalar(
            select(ClienteDB)
            .options(selectinload(ClienteDB.sedes))
            .where(func.lower(func.trim(ClienteDB.nit)) == nit_buscado)
        )
        return registro.a_diccionario() if registro else None


def actualizar(cliente_id, datos):
    with abrir_sesion() as sesion:
        registro = sesion.scalar(
            select(ClienteDB)
            .options(selectinload(ClienteDB.sedes))
            .where(ClienteDB.id == int(cliente_id))
        )
        if registro is None:
            return None
        registro.razon_social = datos["razon_social"]
        registro.nit = datos["nit"]
        registro.telefono = datos["telefono"]
        registro.correo = datos["correo"]
        registro.nombre_contacto = datos["nombre_contacto"]
        registro.sedes = [
            SedeDB(
                nombre=sede["nombre"],
                direccion=sede["direccion"],
                telefono=sede["telefono"],
            )
            for sede in datos["sedes"]
        ]
        sesion.flush()
        return registro.a_diccionario()


def eliminar(cliente_id):
    with abrir_sesion() as sesion:
        registro = sesion.get(ClienteDB, int(cliente_id))
        if registro is None:
            return False
        sesion.delete(registro)
        return True
