from datetime import datetime, timedelta

from inventario import registrar_entrada_inventario
from pendientes import completar_pendientes
from productos import buscar_producto_por_codigo
from repositories import produccion_repository


def registrar_produccion():

    print("\n======= REGISTRO DE PRODUCCION =======\n")

    orden_produccion = input("Orden de producción: ")
    producto = buscar_producto_por_codigo(input("Código del producto: "))
    if producto is None:
        print("El código no existe.")
        return
    cantidad = int(input("Cantidad: "))
    fecha = input("Fecha: ")

    # Datos calculados automáticamente
    lote = generar_lote(producto, fecha)
    fecha_vencimiento = calcular_fecha_vencimiento(fecha, producto["dias_vencimiento"])
    valor_lote = calcular_valor_lote(cantidad, producto)

    print("=========== RESUMEN ============")

    print("Orden: ", orden_produccion)
    print("Producto: ", producto["nombre"])
    print("Cantidad: ", cantidad)
    print("Fecha: ", fecha)
    print("Lote: ", lote)
    print("Fecha vencimiento: ", fecha_vencimiento)
    print("Valor lote: ", valor_lote)

    nueva_produccion = {
        "orden": orden_produccion,
        "codigo": producto["codigo"],
        "nombre": producto["nombre"],
        "cantidad": cantidad,
        "fecha_fabricacion": fecha,
        "lote": lote,
        "fecha_vencimiento": fecha_vencimiento,
        "valor_lote": valor_lote,
    }

    produccion_repository.agregar(nueva_produccion)

    cantidad_sobrante = completar_pendientes(
        nueva_produccion["codigo"],
        nueva_produccion["cantidad"]
    )

    if cantidad_sobrante > 0:

        entrada_inventario = {
            "codigo": nueva_produccion["codigo"],
            "cantidad": cantidad_sobrante,
            "lote": nueva_produccion["lote"],
            "fecha_fabricacion": nueva_produccion["fecha_fabricacion"],
            "fecha_vencimiento": nueva_produccion["fecha_vencimiento"]
        }

        registrar_entrada_inventario(entrada_inventario)

    print("\nProducción registrada correctamente.\n")

def generar_lote(producto, fecha):
    fecha_objeto = datetime.strptime(fecha, "%d/%m/%Y")
    fecha_lote = fecha_objeto.strftime("%y%m%d")
    codigo_producto = producto["codigo"][-2:]
    lote = fecha_lote + codigo_producto
    return lote

def calcular_fecha_vencimiento(fecha, dias_vencimiento):
    fecha_objeto = datetime.strptime(fecha, "%d/%m/%Y")
    fecha_vencimiento = fecha_objeto + timedelta(days=dias_vencimiento)
    fecha_formateada = fecha_vencimiento.strftime("%d/%m/%Y")
    return fecha_formateada

def calcular_valor_lote(cantidad, producto):
    return cantidad * producto["precio"]

def mostrar_producciones():

    print("\n======= PRODUCCIONES =======\n")

    if not produccion_repository.listar():
        print("No hay producciones registradas.\n")
        return

    for produccion in produccion_repository.listar():
        print("Orden:", produccion["orden"])
        print("Codigo:", produccion["codigo"])
        print("Nombre:", produccion["nombre"])
        print("Cantidad:", produccion["cantidad"])
        print("Lote:", produccion["lote"])
        print("Fecha de vencimiento:", produccion["fecha_vencimiento"])
        print("Valor del lote:", produccion["valor_lote"])
        print("----------------------------")