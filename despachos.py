from repositories import despacho_repository

def registrar_despacho(cuenta_cobro, producto, lote, cantidad_despachada):
    despacho = {
        "cuenta_cobro": cuenta_cobro["consecutivo"],
        "fecha": cuenta_cobro["fecha"],
        "codigo": producto["codigo"],
        "nombre": producto["nombre"],
        "cliente": cuenta_cobro["cliente"]["razon_social"],
        "lote": lote["lote"],
        "cantidad_despachada": cantidad_despachada,
        "fecha_fabricacion": lote["fecha_fabricacion"],
        "fecha_vencimiento": lote["fecha_vencimiento"],
    }

    despacho_repository.agregar(despacho)

def buscar_despachos_por_cuenta():
    pass

def obtener_lote_etiqueta(numero_cuenta):

    despachos_cuenta = despacho_repository.buscar_por_cuenta(numero_cuenta)

    if not despachos_cuenta:
        return None

    return despachos_cuenta[-1]

def mostrar_etiqueta(despacho):

    if despacho is None:
        print("No existe esa cuenta de cobro.")
        return

    print("==========")
    print("-ETIQUETA-")
    print("==========")
    print("Producto:", despacho["nombre"])
    print("Lote:", despacho["lote"])
    print("Fabricación:", despacho["fecha_fabricacion"])
    print("Vencimiento:", despacho["fecha_vencimiento"])

def mostrar_despachos():

    despachos = despacho_repository.listar()

    if not despachos:

        print("No hay despachos.\n")

        return

    print("\n===== DESPACHOS =====:\n")

    for despacho in despachos:

        print("Cuenta: ", despacho["cuenta_cobro"])
        print("Cliente: ", despacho["cliente"])
        print("Producto: ", despacho["nombre"])
        print("Fabricación:", despacho["fecha_fabricacion"])
        print("Vencimiento:", despacho["fecha_vencimiento"])
        print("Lote: ", despacho["lote"])
        print("Cantidad: ", despacho["cantidad_despachada"])
        print("------------------------\n")