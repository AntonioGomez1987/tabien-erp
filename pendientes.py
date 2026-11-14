from repositories import pendiente_repository


# ESTADO_PENDIENTE = "Pendiente"
# ESTADO_PARCIAL = "Parcial"
# ESTADO_COMPLETADO = "Completado"

def registrar_pendiente(cuenta_cobro, producto, cantidad_pendiente):

    pendiente = {
        "cuenta_cobro": cuenta_cobro["consecutivo"],
        "codigo": producto["codigo"],
        "nombre": producto["nombre"],
        "cantidad_pendiente": cantidad_pendiente,
        "cliente": cuenta_cobro["cliente"]["razon_social"],
        "fecha": cuenta_cobro["fecha"],
        "estado": "Pendiente"
    }

    pendiente_repository.agregar(pendiente)

    print(f"\nQuedaron {cantidad_pendiente} unidades pendientes.")
    print("El pedido fue registrado en pendientes.")

def buscar_pendientes_por_codigo():
    pass

def completar_pendientes(codigo, cantidad):

    cantidad_disponible = cantidad

    pendientes = pendiente_repository.listar()

    for pendiente in pendientes:

        cantidad_pendiente = pendiente["cantidad_pendiente"]

        if pendiente["codigo"] != codigo:
            continue

        if cantidad_disponible >= cantidad_pendiente:

            cantidad_disponible -= cantidad_pendiente

            pendiente["cantidad_pendiente"] = 0
            pendiente["estado"] = "Completado"
            pendiente_repository.guardar_cambios()

            if cantidad_disponible == 0:
                return cantidad_disponible

        else:

            pendiente["cantidad_pendiente"] -= cantidad_disponible

            cantidad_disponible = 0

            pendiente["estado"] = "Parcial"
            pendiente_repository.guardar_cambios()

            return cantidad_disponible

    return cantidad_disponible

def mostrar_pendientes():

    pendientes = pendiente_repository.listar()

    if not pendientes:
        print("No hay pendientes registrados.\n")
        return

    print("\n===== PEDIDOS PENDIENTES =====\n")

    for pendiente in pendientes:
        print("Cuenta:", pendiente["cuenta_cobro"])
        print("Producto:", pendiente["nombre"])
        print("Pendiente:", pendiente["cantidad_pendiente"])
        print("Estado:", pendiente["estado"])
        print("Cliente:", pendiente["cliente"])
        print("Fecha:", pendiente["fecha"])
        print("------------------------")
