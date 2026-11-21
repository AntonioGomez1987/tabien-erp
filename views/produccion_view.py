from datetime import date

from utils.fechas import normalizar_fecha


def solicitar_datos_produccion():
    print("\n======= REGISTRO DE PRODUCCIÓN =======\n")
    return {
        "orden": input("Orden de producción: "),
        "codigo": input("Código del producto: "),
        "cantidad": input("Cantidad: "),
        "fecha": solicitar_fecha_produccion(),
    }


def solicitar_fecha_produccion():
    while True:
        fecha = input("Fecha (DD/MM/AAAA): ").strip()
        try:
            return normalizar_fecha(fecha, "La fecha de producción")
        except ValueError as error:
            print(error)


def mostrar_resultado(produccion, cantidad_para_inventario):
    cantidad_asignada = produccion.cantidad - cantidad_para_inventario
    print("\n=========== RESUMEN ============")
    print("Orden: ", produccion.orden)
    print("Producto: ", produccion.nombre)
    print("Cantidad producida: ", produccion.cantidad)
    print("Fecha: ", produccion.fecha_fabricacion)
    print("Lote: ", produccion.lote)
    print("Fecha de vencimiento: ", produccion.fecha_vencimiento)
    print("Valor de producción: ", produccion.valor_lote)
    print("Unidades asignadas a pendientes: ", cantidad_asignada)
    print("Unidades agregadas a inventario: ", cantidad_para_inventario)


def preguntar_entrega_pendientes(asignaciones):
    cantidad = sum(asignacion["cantidad"] for asignacion in asignaciones)
    while True:
        respuesta = input(
            f"Se asignaron {cantidad} unidades a pedidos. "
            "¿Ya fueron entregadas al cliente? (S/N): "
        ).strip().upper()
        if respuesta in ("S", "N"):
            return respuesta == "S"
        print("Ingrese S para confirmar la entrega o N para dejarlo listo para entregar.")


def solicitar_fecha_entrega():
    hoy = date.today().strftime("%d/%m/%Y")
    while True:
        fecha = input(f"Fecha de entrega (DD/MM/AAAA, Enter para {hoy}): ").strip()
        try:
            return normalizar_fecha(fecha or hoy, "La fecha de entrega")
        except ValueError as error:
            print(error)


def mostrar_entrega_registrada(asignaciones, fecha):
    cantidad = sum(asignacion["cantidad"] for asignacion in asignaciones)
    print(f"Se registró la entrega de {cantidad} unidades con fecha {fecha}.")


def mostrar_pendientes_listos(asignaciones):
    cantidad = sum(asignacion["cantidad"] for asignacion in asignaciones)
    print(f"Quedaron {cantidad} unidades listas para entregar; aparecerán en pendientes.")


def preguntar_otra_produccion():
    while True:
        respuesta = input("¿Desea registrar otra producción? (S/N): ").strip().upper()
        if respuesta in ("S", "N"):
            return respuesta == "S"
        print("Ingrese S para registrar otra producción o N para volver al menú.")


def mostrar_resumenes_diarios(resumenes):
    if not resumenes:
        print("No hay producciones registradas.\n")
        return

    print("\n======= PRODUCCIÓN POR PRODUCTO Y DÍA =======\n")
    for resumen in resumenes:
        print("Producto:", resumen["nombre"])
        print("Código:", resumen["codigo"])
        print("Órdenes:", ", ".join(resumen["ordenes"]) or "Sin número")
        print("Cantidad total:", resumen["cantidad"])
        print("Fecha de fabricación:", resumen["fecha_fabricacion"])
        print("Lote:", resumen["lote"])
        print("Fecha de vencimiento:", resumen["fecha_vencimiento"])
        print("Valor total:", resumen["valor_lote"])
        print("----------------------------")


def mostrar_error(mensaje):
    print(f"\nNo se pudo registrar la producción: {mensaje}\n")
