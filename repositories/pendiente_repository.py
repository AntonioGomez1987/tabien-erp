from data.data import pendientes, guardar

def listar():
    return pendientes

def agregar(pendiente):
    pendientes.append(pendiente)
    guardar()

def buscar_por_codigo(codigo):
    resultados = []

    for pendiente in pendientes:
        if pendiente["codigo"] == codigo:
            resultados.append(pendiente)

    return resultados

def guardar_cambios():
    guardar()
