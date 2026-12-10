from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from data.database import abrir_sesion
from models.db_models import ClienteDB, SedeDB


def _sede_api_dict(sede):
    """Serializa una sede con sus identificadores para la API REST."""
    return {
        "id": sede.id,
        "cliente_id": sede.cliente_id,
        "nombre": sede.nombre,
        "direccion": sede.direccion,
        "telefono": sede.telefono,
    }


def _cliente_api_dict(cliente):
    """Serializa un cliente y sus sedes sin depender de los modelos de consola."""
    return {
        "id": cliente.id,
        "razon_social": cliente.razon_social,
        "nit": cliente.nit,
        "telefono": cliente.telefono,
        "correo": cliente.correo,
        "nombre_contacto": cliente.nombre_contacto,
        "sedes": [_sede_api_dict(sede) for sede in cliente.sedes],
    }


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
        id=cliente["id"],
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


def existe_nit(nit, excluir_cliente_id=None):
    nit_buscado = nit.strip().casefold()
    consulta = select(ClienteDB.id).where(
        func.lower(func.trim(ClienteDB.nit)) == nit_buscado
    )
    if excluir_cliente_id is not None:
        consulta = consulta.where(ClienteDB.id != int(excluir_cliente_id))
    with abrir_sesion() as sesion:
        return sesion.scalar(consulta) is not None


def listar_api():
    with abrir_sesion() as sesion:
        registros = sesion.scalars(
            select(ClienteDB)
            .options(selectinload(ClienteDB.sedes))
            .order_by(ClienteDB.id)
        ).all()
        return [_cliente_api_dict(registro) for registro in registros]


def crear_api(datos):
    datos_cliente = {campo: valor for campo, valor in datos.items() if campo != "sedes"}
    registro = ClienteDB(
        **datos_cliente,
        sedes=[SedeDB(**sede) for sede in datos.get("sedes", [])],
    )
    with abrir_sesion() as sesion:
        sesion.add(registro)
        sesion.flush()
        return _cliente_api_dict(registro)


def buscar_api_por_id(cliente_id):
    with abrir_sesion() as sesion:
        registro = sesion.scalar(
            select(ClienteDB)
            .options(selectinload(ClienteDB.sedes))
            .where(ClienteDB.id == int(cliente_id))
        )
        return _cliente_api_dict(registro) if registro else None


def actualizar_api(cliente_id, datos):
    with abrir_sesion() as sesion:
        registro = sesion.get(ClienteDB, int(cliente_id))
        if registro is None:
            return None
        for campo, valor in datos.items():
            setattr(registro, campo, valor)
        sesion.flush()
        return _cliente_api_dict(registro)


def eliminar_api(cliente_id):
    with abrir_sesion() as sesion:
        registro = sesion.get(ClienteDB, int(cliente_id))
        if registro is None:
            return False
        sesion.delete(registro)
        sesion.flush()
        return True
