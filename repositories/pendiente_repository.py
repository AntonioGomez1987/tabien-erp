from data.data import pendientes, guardar

def listar():
    return pendientes

def agregar(pendiente):
    pendientes.append(pendiente)
    guardar()

def buscar_por_codigo(codigo):
    codigo_buscado = codigo.strip().upper()
    resultados = []

    for pendiente in pendientes:
        if pendiente["codigo"].strip().upper() == codigo_buscado:
            resultados.append(pendiente)

    return resultados

def guardar_cambios():
    guardar()
