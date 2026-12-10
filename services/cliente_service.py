from models.cliente import Cliente, Sede
from repositories import cliente_repository
from sqlalchemy.exc import IntegrityError


class ClienteDuplicadoError(ValueError):
    """El NIT ya pertenece a otro cliente."""


def registrar_cliente(datos):
    """Valida el cliente y sus sedes antes de pedirle al repositorio que lo guarde."""
    nit = str(datos.get("nit") or "").strip()
    if not nit or nit == "0":
        raise ValueError("Ingrese un NIT válido para registrar un cliente nuevo.")
    if cliente_repository.buscar_por_nit(nit):
        raise ValueError(f"Ya existe un cliente con el NIT {nit}.")

    sedes_recibidas = datos.get("sedes", [])
    if not isinstance(sedes_recibidas, list):
        raise ValueError("Las sedes deben recibirse como una lista.")

    sedes = []
    for sede in sedes_recibidas:
        nombre_sede = str(sede.get("nombre", ""))
        direccion_sede = str(sede.get("direccion", ""))
        if not direccion_sede.strip():
            raise ValueError("La dirección de cada sede es obligatoria al registrarla.")
        sedes.append(
            Sede(
                nombre=nombre_sede,
                direccion=direccion_sede,
                telefono=str(sede.get("telefono", "")),
            )
        )

    cliente = Cliente(
        id=cliente_repository.siguiente_id(),
        razon_social=str(datos.get("razon_social", "")),
        nit=nit,
        telefono=str(datos.get("telefono", "")),
        correo=str(datos.get("correo", "")),
        nombre_contacto=str(datos.get("nombre_contacto", "")),
        sedes=tuple(sedes),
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


def listar_clientes_api():
    return cliente_repository.listar_api()


def buscar_cliente_api(cliente_id):
    return cliente_repository.buscar_api_por_id(cliente_id)


def crear_cliente_api(datos):
    datos = _normalizar_cliente_api(datos, incluir_sedes=True)
    if cliente_repository.existe_nit(datos["nit"]):
        raise ClienteDuplicadoError(
            f"Ya existe un cliente con el NIT {datos['nit']}."
        )
    try:
        return cliente_repository.crear_api(datos)
    except IntegrityError as error:
        # La restricción UNIQUE de MySQL también protege ante dos altas simultáneas.
        raise ClienteDuplicadoError(
            f"Ya existe un cliente con el NIT {datos['nit']}."
        ) from error


def actualizar_cliente_api(cliente_id, datos):
    datos = _normalizar_cliente_api(datos)
    if cliente_repository.buscar_api_por_id(cliente_id) is None:
        return None
    if cliente_repository.existe_nit(datos["nit"], excluir_cliente_id=cliente_id):
        raise ClienteDuplicadoError(
            f"Ya existe otro cliente con el NIT {datos['nit']}."
        )
    try:
        return cliente_repository.actualizar_api(cliente_id, datos)
    except IntegrityError as error:
        raise ClienteDuplicadoError(
            f"Ya existe otro cliente con el NIT {datos['nit']}."
        ) from error


def eliminar_cliente_api(cliente_id):
    return cliente_repository.eliminar_api(cliente_id)


def _normalizar_cliente_api(datos, incluir_sedes=False):
    nit = str(datos.get("nit") or "").strip()
    razon_social = str(datos.get("razon_social") or "").strip()
    if not razon_social:
        raise ValueError("La razón social es obligatoria.")
    if not nit or nit == "0":
        raise ValueError("Ingrese un NIT válido.")
    normalizados = {
        "razon_social": razon_social,
        "nit": nit,
        "telefono": str(datos.get("telefono") or "").strip(),
        "correo": str(datos.get("correo") or "").strip(),
        "nombre_contacto": str(datos.get("nombre_contacto") or "").strip(),
    }
    if incluir_sedes:
        sedes = datos["sedes"]
        if not isinstance(sedes, list) or not sedes:
            raise ValueError("El cliente debe tener al menos una sede.")
        normalizados["sedes"] = [
            {
                "nombre": str(sede.get("nombre") or "").strip(),
                "direccion": str(sede.get("direccion") or "").strip(),
                "telefono": str(sede.get("telefono") or "").strip(),
            }
            for sede in sedes
        ]
    return normalizados
