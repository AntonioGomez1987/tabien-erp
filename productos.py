# Catálogo de productos del sistema

from repositories import producto_repository

def registrar_producto():

    print("\n====== REGISTRAR NUEVO PRODUCTO ======\n")

    codigo = input("Ingrese el codigo del producto: ")
    nombre = input("Ingrese el nombre del producto: ")
    precio = input("Ingrese el precio del producto: ")
    dias_vencimiento = int(input("Ingrese los dias vencimiento: "))

    print("=========== RESUMEN ============")

    print("codigo: ", codigo)
    print("nombre: ", nombre)
    print("precio: ", precio)
    print("dias_vencimiento: ", dias_vencimiento)

    while True:

        opcion = input("\n¿Desea guardar? (S/N): ").strip().upper()

        if opcion == "N":
            break

        elif opcion != "S":
            print("Opcion incorrecto")

    producto = {
        "id": producto_repository.siguiente_id(),
        "codigo": codigo,
        "nombre": nombre,
        "precio": precio,
        "dias_vencimiento": dias_vencimiento
    }

    producto_repository.agregar(producto)
    print("\nProducto registrado correctamente.\n")

def buscar_producto_por_codigo(codigo):

    return producto_repository.buscar_por_codigo(codigo)

def buscar_producto_id(id):

    return producto_repository.buscar_por_id(id)
