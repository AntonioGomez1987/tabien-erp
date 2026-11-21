from data.data import pendientes, guardar

def listar():
    return pendientes

def agregar(pendiente):
    pendientes.append(pendiente)
    guardar()

def siguiente_id():
    return max(
        (int(pendiente["id"]) for pendiente in pendientes if pendiente.get("id") is not None),
        default=0,
    ) + 1

def buscar_por_id(pendiente_id):
    for pendiente in pendientes:
        if pendiente.get("id") == pendiente_id:
            return pendiente
    return None

def buscar_por_codigo(codigo):
    codigo_buscado = codigo.strip().upper()
    resultados = []

    for pendiente in pendientes:
        if pendiente["codigo"].strip().upper() == codigo_buscado:
            resultados.append(pendiente)

    return resultados

def guardar_cambios():
    guardar()
