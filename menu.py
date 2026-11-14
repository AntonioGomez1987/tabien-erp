from repositories import producto_repository

def mostrar_productos():

    if not producto_repository.listar():

        print("No hay productos registrados.")
        return

    print("\n===== LISTA DE PRODUCTOS =====\n")

    for producto in producto_repository.listar():

        print("ID: ", producto["id"])
        print("Código: ", producto["codigo"])
        print("Nombre: ", producto["nombre"])
        print("Precio: ", producto["precio"])
        print("-----------------------------")
