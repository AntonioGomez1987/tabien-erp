def solicitar_datos_producto():
    """Lee texto desde consola; las reglas y conversiones pertenecen al servicio."""
    print("\n====== REGISTRAR NUEVO PRODUCTO ======\n")
    return {
        "codigo": input("Código del producto: "),
        "nombre": input("Nombre del producto: "),
        "precio": input("Precio del producto: "),
        "dias_vencimiento": input("Días de vencimiento: "),
    }


def confirmar_datos_producto(datos):
    print("\n=========== RESUMEN ===========")
    print("Código:", datos["codigo"])
    print("Nombre:", datos["nombre"])
    print("Precio:", datos["precio"])
    print("Días de vencimiento:", datos["dias_vencimiento"])

    while True:
        respuesta = input("¿Desea guardar? (S/N): ").strip().upper()
        if respuesta == "S":
            return True
        if respuesta == "N":
            print("Registro cancelado.")
            return False
        print("Ingrese S para guardar o N para cancelar.")


def mostrar_productos(productos):
    if not productos:
        print("No hay productos registrados.")
        return

    print("\n===== LISTA DE PRODUCTOS =====\n")
    for producto in productos:
        print(f"ID: {producto.id}")
        print(f"Código: {producto.codigo}")
        print(f"Nombre: {producto.nombre}")
        print(f"Precio: {producto.precio}")
        print("-----------------------------")


def mostrar_producto_registrado(producto):
    print(f"\nProducto {producto.codigo} ({producto.nombre}) registrado correctamente.\n")


def mostrar_error(mensaje):
    print(f"\nNo se pudo registrar el producto: {mensaje}\n")
