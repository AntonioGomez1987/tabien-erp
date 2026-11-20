def mostrar_inventario(lotes):
    if not lotes:
        print("No hay inventario registrado.\n")
        return

    print("\n===== INVENTARIO =====\n")
    for lote in lotes:
        print(f"Código: {lote.codigo}")
        print(f"Cantidad: {lote.cantidad}")
        print(f"Lote: {lote.lote}")
        print(f"Fecha de fabricación: {lote.fecha_fabricacion}")
        print(f"Fecha de vencimiento: {lote.fecha_vencimiento}")
        print("----------------------")


def mostrar_stock_productos(productos):
    print("\n===== STOCK DE PRODUCTOS =====\n")
    for producto in productos:
        print(f"Código: {producto['codigo']}")
        print(f"Nombre: {producto['nombre']}")
        print(f"Stock: {producto['stock']}")
        print("-----------------------------")


def mostrar_error(mensaje):
    print(f"\nNo se pudo procesar el inventario: {mensaje}\n")
