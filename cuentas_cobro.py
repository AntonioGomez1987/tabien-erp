

from clientes import mostrar_clientes, buscar_cliente_por_id
from inventario import descontar_inventario
from menu import mostrar_productos
from pendientes import registrar_pendiente
from productos import buscar_producto_id
from repositories import cuenta_cobro_repository


def registrar_cuenta_cobro():

    print("\n===== REGISTRO CUENTA DE COBRO =====\n")

    consecutivo = generar_numero_cuenta()

    fecha = input("Ingrese la fecha del cuenta: ")

    cliente = seleccionar_cliente()

    sede = seleccionar_sede(cliente)

    detalle_productos = agregar_productos()

    subtotal = calcular_total_productos(detalle_productos)

    valor_domicilio = solicitar_valor_domicilio()

    forma_pago = solicitar_forma_pago()

    total = subtotal + valor_domicilio

    print("=========== RESUMEN ============")

    print("Numero de cuenta de cobro: ", consecutivo)
    print("Fecha: ", fecha)
    print("\nCliente: ", "\n\t", cliente["razon_social"], "NIT: ", cliente["nit"])
    print("Sede: ", sede["nombre"])
    print("\nProductos:")
    for producto in detalle_productos:
        print("\t", producto["nombre"], )
        print("\t", producto["cantidad"], "X", producto["precio"], "=", producto["subtotal"])
    print("Forma de pago: ", forma_pago)
    print("Valor domicilio: ", valor_domicilio)
    print("Total: ", total)

    while True:

        opcion = input("Desea guardar? (S/N): ").strip().upper()

        if opcion in ("S", "N"):
            break

        print("Opción inválida.")

    if opcion == "S":

        cuenta_cobro = {
            "consecutivo": consecutivo,
            "fecha": fecha,
            "cliente": cliente,
            "sede": sede,
            "productos": detalle_productos,
            "forma_pago": forma_pago,
            "valor_domicilio": valor_domicilio,
            "total": total
        }

        cuenta_cobro_repository.agregar(cuenta_cobro)

        for producto in cuenta_cobro["productos"]:

            cantidad_pendiente = descontar_inventario(
                cuenta_cobro,
                producto
            )

            cantidad_entregada = producto["cantidad"] - cantidad_pendiente

            print("----------------------------------")
            print("Producto:", producto["nombre"])
            print("Solicitadas:", producto["cantidad"])
            print("Entregadas:", cantidad_entregada)
            print("Pendientes:", cantidad_pendiente)

            if cantidad_pendiente > 0:
                registrar_pendiente(
                    cuenta_cobro,
                    producto,
                    cantidad_pendiente
                )

        print("\nCuenta de cobro registrada correctamente.")

    elif opcion == "N":

        print("Operación cancelada")

def mostrar_cuentas_cobro():
    pass

def buscar_cuenta_por_numero():
    pass

def generar_numero_cuenta():

    PREFIJO = "CDC"

    cuentas = cuenta_cobro_repository.listar()

    if len(cuentas) == 0:
        return "CDC0415"

    # Dame el último elemento de la lista
    ultima_cuenta = cuentas[-1]

    ultimo_consecutivo = ultima_cuenta["consecutivo"]

    numero_consecutivo = int(ultimo_consecutivo[-4:])

    siguiente_numero = numero_consecutivo + 1

    nuevo_consecutivo = PREFIJO + str(siguiente_numero).zfill(4)

    return nuevo_consecutivo

def seleccionar_cliente():

    print("\n===== SELECCIONAR CLIENTE =====\n")

    mostrar_clientes()

    while True:

        id_cliente = int(input("Ingrese el ID del cliente: "))

        cliente = buscar_cliente_por_id(id_cliente)

        if cliente is None:
            print("Cliente no encontrado. Intente nuevamente.\n")

        else:
            return cliente

def seleccionar_sede(cliente):

    print("\n===== SELECCIONAR SEDE =====\n")

    while True:

        contador = 1

        for sede in cliente["sedes"]:
            print(contador, "-", sede["nombre"])
            print("Dirección:", sede["direccion"])
            contador += 1

        opcion = int(input("Ingrese el numero del sede: "))

        indice = opcion - 1

        if 1 <= opcion <= len(cliente["sedes"]):
            return cliente["sedes"][indice]

        else:

            print("Ingrese un número válido.\n")

def agregar_productos():

    productos_cuenta= []

    while True:

        mostrar_productos()

        id_producto = int(input("Ingrese el ID del producto: "))

        producto = buscar_producto_id(id_producto)

        if producto is None:
            print("El producto no existe. Intente nuevamente.\n")
            continue

        print("Producto:", producto["nombre"])

        cantidad = int(input("Cantidad: "))

        detalle = {
            "codigo": producto["codigo"],
            "nombre": producto["nombre"],
            "cantidad": cantidad,
            "precio": producto["precio"],
            "subtotal": cantidad * producto["precio"]
        }

        productos_cuenta.append(detalle)

        opcion = input("¿Desea agregar otro producto? (S/N):").strip().upper()

        if opcion == "N":
            return productos_cuenta

def calcular_total_productos(productos):

    total = 0

    for producto in productos:

        total += producto["subtotal"]

    return total

def solicitar_valor_domicilio():

    while True:

        opcion = input("¿Tiene domicilio?  (S/N)").strip().upper()

        if opcion == "S":

            valor = int(input("Ingrese el valor del domicilio: "))

            return valor

        elif opcion == "N":

            return 0

        else:

            print("Opcion invalida.\n")

def solicitar_forma_pago():

    formas_pago = [
        "Nequi",
        "Daviplata",
        "Efectivo"

    ]

    while True:

        contador = 1

        for forma_pago in formas_pago:

            print(contador, forma_pago)

            contador += 1

        opcion = int(input("Ingrese el Id del forma pago: "))

        indice = opcion - 1

        if 1 <= opcion <= len(formas_pago):
            return formas_pago[indice]

        else:
            print("Opcion invalida.\n")