from data.data import inventario, guardar

def listar():
    return inventario

def agregar(entrada_inventario):
    codigo_buscado = entrada_inventario["codigo"].strip().upper()
    lote_buscado = str(entrada_inventario["lote"]).strip()

    for lote in inventario:
        if (
            lote["codigo"].strip().upper() == codigo_buscado
            and str(lote["lote"]).strip() == lote_buscado
        ):
            lote["cantidad"] = int(lote["cantidad"]) + int(entrada_inventario["cantidad"])
            guardar()
            return lote

    inventario.append(entrada_inventario)
    guardar()
    return entrada_inventario

def guardar_cambios():
    guardar()

def listar_por_codigo(codigo):
    codigo_buscado = codigo.strip().upper()

    resultados = []

    for lote in inventario:
        if lote["codigo"].strip().upper() == codigo_buscado:
            resultados.append(lote)

    return resultados


