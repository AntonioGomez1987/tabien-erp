def mostrar_pendientes(pendientes):
    if not pendientes:
        print("No hay pendientes registrados.\n")
        return

    print("\n===== PEDIDOS PENDIENTES =====\n")
    for pendiente in pendientes:
        print(f"Cuenta: {pendiente.cuenta_cobro}")
        print(f"Producto: {pendiente.nombre}")
        print(f"Pendiente por producir: {pendiente.cantidad_pendiente}")
        print(f"Listo para entregar: {pendiente.cantidad_lista_para_entregar}")
        for lote in pendiente.lotes_listos:
            print(
                f"  Lote {lote.lote}: {lote.cantidad} unidades "
                f"(fabricado {lote.fecha_fabricacion}, vence {lote.fecha_vencimiento})"
            )
        print(f"Estado: {pendiente.estado}")
        print(f"Cliente: {pendiente.cliente}")
        print(f"Fecha: {pendiente.fecha}")
        print("------------------------")


def mostrar_pendiente_registrado(cantidad):
    print(f"\nQuedaron {cantidad} unidades pendientes.")
    print("El pedido fue registrado en pendientes.")
