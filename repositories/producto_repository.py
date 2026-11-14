from data.data import productos, guardar


def listar():
    return productos


def agregar(producto):
    productos.append(producto)
    guardar()


def buscar_por_codigo(codigo):

    for producto in productos:

        if producto["codigo"] == codigo:
            return producto

    return None


def buscar_por_id(id):

    for producto in productos:

        if producto["id"] == id:
            return producto

    return None

def siguiente_id():
    return max((producto["id"] for producto in productos), default=0) + 1
