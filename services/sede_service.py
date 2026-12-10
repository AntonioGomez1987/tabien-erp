from repositories import sede_repository


def listar_sedes_de_cliente(cliente_id):
    return sede_repository.listar_por_cliente(cliente_id)


def buscar_sede(sede_id):
    return sede_repository.buscar_por_id(sede_id)


def crear_sede(cliente_id, datos):
    datos = _normalizar(datos)
    return sede_repository.crear(cliente_id, datos)


def actualizar_sede(sede_id, datos):
    return sede_repository.actualizar(sede_id, _normalizar(datos))


def eliminar_sede(sede_id):
    return sede_repository.eliminar(sede_id)


def _normalizar(datos):
    nombre = str(datos.get("nombre") or "").strip()
    direccion = str(datos.get("direccion") or "").strip()
    if not nombre:
        raise ValueError("El nombre de la sede es obligatorio.")
    if not direccion:
        raise ValueError("La dirección de la sede es obligatoria.")
    return {
        "nombre": nombre,
        "direccion": direccion,
        "telefono": str(datos.get("telefono") or "").strip(),
    }
