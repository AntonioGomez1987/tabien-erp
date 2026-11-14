from repositories import producto_repository, inventario_repository
from despachos import registrar_despacho

def registrar_entrada_inventario(entrada_inventario):

    inventario_repository.agregar(entrada_inventario)

def registrar_salida_inventario():
    print("Salida de inventario")

# Descuenta inventario aplicando el metodo FIFO
def descontar_inventario(cuenta_cobro, producto):

    codigo = producto["codigo"]
    cantidad = producto["cantidad"]

    cantidad_pendiente = cantidad

    lotes = inventario_repository.listar_por_codigo(codigo)

    for lote_inventario in lotes:

        if lote_inventario["codigo"] != codigo:
            continue

        if lote_inventario["cantidad"] == 0:
            continue

        if lote_inventario["cantidad"] >= cantidad_pendiente:

            cantidad_despachada = cantidad_pendiente

            registrar_despacho(
                cuenta_cobro,
                producto,
                lote_inventario,
                cantidad_despachada
            )

            lote_inventario["cantidad"] -= cantidad_despachada
            inventario_repository.guardar_cambios()

            cantidad_pendiente = 0

            return cantidad_pendiente

        else:

            cantidad_despachada = lote_inventario["cantidad"]

            registrar_despacho(
                cuenta_cobro,
                producto,
                lote_inventario,
                cantidad_despachada
            )

            cantidad_pendiente -= cantidad_despachada

            lote_inventario["cantidad"] = 0
            inventario_repository.guardar_cambios()

    return cantidad_pendiente

def calcular_stock_producto(codigo):

    acumulador = 0

    lotes = inventario_repository.listar_por_codigo(codigo)

    for lote in lotes:

        acumulador += lote["cantidad"]

    return acumulador

def mostrar_inventario():

    elementos = inventario_repository.listar()

    if not elementos:
        print("No hay inventario registrado.\n")
        return

    print("\n===== INVENTARIO =====\n")

    for elemento in elementos:
        print("Código: ", elemento["codigo"])
        print("Cantidad: ", elemento["cantidad"])
        print("Lote: ", elemento["lote"])
        print("Fecha de vencimiento: ", elemento["fecha_vencimiento"])
        print("----------------------")

def mostrar_stock_productos():

    print("\n===== STOCK DE PRODUCTOS =====\n")

    for producto in producto_repository.listar():

        stock = calcular_stock_producto(producto["codigo"])

        print("Código:", producto["codigo"])
        print("Nombre:", producto["nombre"])
        print("Stock:", stock)
        print("-----------------------------")

