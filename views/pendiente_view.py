def mostrar_pendientes(pendientes):
    if not pendientes:
        print("No hay pendientes registrados.\n")
        return

    print("\n===== PEDIDOS PENDIENTES =====\n")
    for pendiente in pendientes:
        print(f"Cuenta: {pendiente.cuenta_cobro}")
        print(f"Producto: {pendiente.nombre}")
        print(f"Pendiente: {pendiente.cantidad_pendiente}")
        print(f"Estado: {pendiente.estado}")
        print(f"Cliente: {pendiente.cliente}")
        print(f"Fecha: {pendiente.fecha}")
        print("------------------------")


def mostrar_pendiente_registrado(cantidad):
    print(f"\nQuedaron {cantidad} unidades pendientes.")
    print("El pedido fue registrado en pendientes.")
