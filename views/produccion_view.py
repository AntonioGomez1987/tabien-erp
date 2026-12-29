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

def solicitar_edicion_produccion(registros):
    if not registros:
        print("No hay producciones registradas para editar.\n")
        return None

    print("\n======= REGISTROS DE PRODUCCIÓN =======\n")
    for registro in registros:
        print(
            f"ID {registro['id']} · {registro['codigo']} · {registro['nombre']} · "
            f"{registro['cantidad']} unidades · {registro['fecha_fabricacion']} · "
            f"Lote {registro['lote']} · Orden {registro['orden'] or 'Sin número'}"
        )
    try:
        produccion_id = int(input("\nID de la producción que desea editar (0 para cancelar): "))
    except ValueError:
        print("El ID debe ser un número entero.\n")
        return None
    if produccion_id == 0:
        return None

    registro = next((fila for fila in registros if fila["id"] == produccion_id), None)
    if registro is None:
        print("No existe una producción con ese ID.\n")
        return None

    print("Deje un campo vacío para conservar su valor actual.")
    print(f"Orden actual: {registro['orden'] or 'Sin número'}")
    orden = input("Nueva orden: ").strip()
    cantidad = input(f"Nueva cantidad [{registro['cantidad']}]: ").strip()
    fecha = input(
        f"Nueva fecha DD/MM/AAAA [{registro['fecha_fabricacion']}]: "
    ).strip()
    return {
        "id": produccion_id,
        "orden": orden if orden else registro["orden"],
        "cantidad": cantidad if cantidad else registro["cantidad"],
        "fecha_fabricacion": fecha or registro["fecha_fabricacion"],
    }


def confirmar_edicion_produccion():
    while True:
        respuesta = input("¿Confirmar la edición y el ajuste de inventario? (S/N): ").strip().upper()
        if respuesta in ("S", "N"):
            return respuesta == "S"
        print("Ingrese S para confirmar o N para cancelar.")


def mostrar_produccion_actualizada(registro):
    print("\nProducción actualizada correctamente.")
    print(f"ID: {registro['id']} · Orden: {registro['orden'] or 'Sin número'}")
    print(f"Producto: {registro['codigo']} · {registro['nombre']}")
    print(f"Cantidad: {registro['cantidad']} · Fecha: {registro['fecha_fabricacion']}")
    print(f"Lote: {registro['lote']} · Vencimiento: {registro['fecha_vencimiento']}\n")


def mostrar_error_edicion(mensaje):
    print(f"\nNo se pudo editar la producción: {mensaje}\n")

def mostrar_error(mensaje):
    print(f"\nNo se pudo registrar la producción: {mensaje}\n")
