from data.data import inventario, guardar

def listar():
    return inventario

def agregar(entrada_inventario):
    inventario.append(entrada_inventario)
    guardar()

def guardar_cambios():
    guardar()

def listar_por_codigo(codigo):

    resultados = []

    for lote in inventario:
        if lote["codigo"] == codigo:
            resultados.append(lote)

    return resultados


