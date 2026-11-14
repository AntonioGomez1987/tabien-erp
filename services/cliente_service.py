from models.cliente import Cliente, Sede
from repositories import cliente_repository


def registrar_cliente(datos):
    """Valida el cliente y sus sedes antes de pedirle al repositorio que lo guarde."""
    nit = str(datos.get("nit", "")).strip()
    if cliente_repository.buscar_por_nit(nit):
        raise ValueError(f"Ya existe un cliente con el NIT {nit}.")

    sedes_recibidas = datos.get("sedes", [])
    if not isinstance(sedes_recibidas, list):
        raise ValueError("Las sedes deben recibirse como una lista.")

    sedes = tuple(
        Sede(
            nombre=str(sede.get("nombre", "")),
            direccion=str(sede.get("direccion", "")),
        )
        for sede in sedes_recibidas
    )

    cliente = Cliente(
        id=cliente_repository.siguiente_id(),
        razon_social=str(datos.get("razon_social", "")),
        nit=nit,
        telefono=str(datos.get("telefono", "")),
        correo=str(datos.get("correo", "")),
        nombre_contacto=str(datos.get("nombre_contacto", "")),
        sedes=sedes,
    )
    cliente_repository.agregar(cliente.a_diccionario())
    return cliente


def listar_clientes():
    return [Cliente.desde_diccionario(registro) for registro in cliente_repository.listar()]


def buscar_por_id(cliente_id):
    registro = cliente_repository.buscar_por_id(cliente_id)
    return Cliente.desde_diccionario(registro) if registro else None


def buscar_por_nit(nit):
    registro = cliente_repository.buscar_por_nit(str(nit))
    return Cliente.desde_diccionario(registro) if registro else None
