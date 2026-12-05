from utils.fechas import normalizar_fecha


def mostrar_clientes(clientes):
    print("\n===== SELECCIONAR CLIENTE =====\n")
    for cliente in clientes:
        print(f"ID: {cliente.id} | {cliente.razon_social} | NIT: {cliente.nit}")


def solicitar_id_cliente():
    return input("Ingrese el ID del cliente: ").strip()


def mostrar_sedes(cliente):
    print("\n===== SELECCIONAR SEDE =====\n")
    for indice, sede in enumerate(cliente.sedes, start=1):
        direccion = sede.direccion or "Dirección no registrada"
        print(f"{indice}. {sede.nombre} — {direccion}")


def solicitar_numero_sede():
    return input("Ingrese el número de la sede: ").strip()


def solicitar_fecha():
    while True:
        fecha = input("Ingrese la fecha de la cuenta (DD/MM/AAAA): ").strip()
        try:
            return normalizar_fecha(fecha, "La fecha de la cuenta")
        except ValueError as error:
            print(error)


def solicitar_productos(productos):
    lineas = []
    while True:
        print("\n===== PRODUCTOS =====\n")
        for producto in productos:
            print(f"ID: {producto.id} | {producto.codigo} | {producto.nombre} | ${producto.precio}")
        lineas.append({
            "producto_id": input("Ingrese el ID del producto: ").strip(),
            "cantidad": input("Cantidad: ").strip(),
        })
        if not preguntar_si_no("¿Desea agregar otro producto? (S/N): "):
            return lineas


def solicitar_valor_domicilio():
    if not preguntar_si_no("¿Tiene domicilio? (S/N): "):
        return "0"
    return input("Ingrese el valor del domicilio: ").strip()


def solicitar_forma_pago(formas_pago):
    print("\n===== FORMA DE PAGO =====\n")
    for indice, forma_pago in enumerate(formas_pago, start=1):
        print(f"{indice}. {forma_pago}")
    return input("Seleccione la forma de pago: ").strip()


def mostrar_resumen(cuenta):
    print("\n=========== RESUMEN ===========")
    print("Número de cuenta de cobro:", cuenta.consecutivo)
    print("Fecha:", cuenta.fecha)
    print("Cliente:", cuenta.cliente["razon_social"], "NIT:", cuenta.cliente["nit"])
    print("Sede:", cuenta.sede["nombre"], "—", cuenta.sede["direccion"])
    print("Productos:")
    for producto in cuenta.productos:
        print(
            f"  {producto.nombre}: {producto.cantidad} x ${producto.precio} "
            f"= ${producto.subtotal}"
        )
    print("Forma de pago:", cuenta.forma_pago)
    print("Valor domicilio:", cuenta.valor_domicilio)
    print("Total:", cuenta.total)


def confirmar_guardado():
    return preguntar_si_no("¿Desea guardar la cuenta? (S/N): ")


def mostrar_cuenta_registrada(cuenta, resultados):
    print(f"\nCuenta {cuenta.consecutivo} registrada correctamente.")
    for resultado in resultados:
        print("----------------------------------")
        print("Producto:", resultado["producto"])
        print("Solicitadas:", resultado["solicitadas"])
        print("Entregadas:", resultado["entregadas"])
        print("Pendientes:", resultado["pendientes"])


def mostrar_operacion_cancelada():
    print("Operación cancelada.")


def mostrar_error(mensaje):
    print(f"\nNo se pudo registrar la cuenta de cobro: {mensaje}\n")


def preguntar_si_no(mensaje):
    while True:
        respuesta = input(mensaje).strip().upper()
        if respuesta in ("S", "N"):
            return respuesta == "S"
        print("Ingrese S o N.")
from utils.fechas import normalizar_fecha
