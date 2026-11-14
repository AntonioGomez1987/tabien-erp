from data.data import producciones, guardar

def listar():

    return producciones

def agregar(produccion):

    producciones.append(produccion)
    guardar()
