from data.data import clientes, guardar

def listar():
    return clientes

def agregar(cliente):

    clientes.append(cliente)
    guardar()

def siguiente_id():
    return max((cliente["id"] for cliente in clientes), default=0) + 1

def buscar_por_id(id):

    for cliente in clientes:

        if cliente["id"] == id:

            return cliente

    return None

def buscar_por_nit(nit):
    nit_buscado = nit.strip().casefold()

    for cliente in clientes:
        if cliente["nit"].strip().casefold() == nit_buscado:
            return cliente

    return None
