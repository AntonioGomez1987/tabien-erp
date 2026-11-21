from datetime import datetime, timedelta

from models.produccion import Produccion
from repositories import produccion_repository
from services import inventario_service, pendiente_service, producto_service


def registrar_produccion(datos):
    codigo = str(datos.get("codigo", "")).strip().upper()
    producto = producto_service.buscar_por_codigo(codigo)
    if producto is None:
        raise ValueError(f"No existe un producto con el código {codigo}.")

    try:
        cantidad = int(datos.get("cantidad", ""))
    except (TypeError, ValueError) as error:
        raise ValueError("La cantidad debe ser un número entero.") from error
    if cantidad <= 0:
        raise ValueError("La cantidad debe ser mayor que cero.")

    try:
        fecha_objeto = datetime.strptime(
            str(datos.get("fecha", "")).strip(), "%d/%m/%Y"
        )
    except ValueError as error:
        raise ValueError("La fecha debe tener el formato DD/MM/AAAA.") from error

    fecha = fecha_objeto.strftime("%d/%m/%Y")
    lote = generar_lote(producto.codigo, fecha_objeto)
    fecha_vencimiento = (fecha_objeto + timedelta(days=producto.dias_vencimiento))
    produccion = Produccion(
        orden=str(datos.get("orden", "")),
        codigo=producto.codigo,
        nombre=producto.nombre,
        cantidad=cantidad,
        fecha_fabricacion=fecha,
        lote=lote,
        fecha_vencimiento=fecha_vencimiento.strftime("%d/%m/%Y"),
        valor_lote=cantidad * producto.precio,
    )
    produccion_repository.agregar(produccion.a_diccionario())

    datos_lote = {
        "lote": produccion.lote,
        "fecha_fabricacion": produccion.fecha_fabricacion,
        "fecha_vencimiento": produccion.fecha_vencimiento,
    }
    cantidad_sobrante, asignaciones = pendiente_service.asignar_produccion(
        produccion.codigo,
        datos_lote,
        produccion.cantidad,
    )
    if cantidad_sobrante > 0:
        inventario_service.registrar_entrada({
            "codigo": produccion.codigo,
            "cantidad": cantidad_sobrante,
            "lote": produccion.lote,
            "fecha_fabricacion": produccion.fecha_fabricacion,
            "fecha_vencimiento": produccion.fecha_vencimiento,
        })

    return produccion, cantidad_sobrante, asignaciones


def listar_resumenes_diarios():
    resumenes = {}
    for registro in produccion_repository.listar():
        produccion = Produccion.desde_diccionario(registro)
        clave = (produccion.codigo, produccion.fecha_fabricacion)

        if clave not in resumenes:
            resumenes[clave] = {
                "codigo": produccion.codigo,
                "nombre": produccion.nombre,
                "cantidad": 0,
                "fecha_fabricacion": produccion.fecha_fabricacion,
                "lote": produccion.lote,
                "fecha_vencimiento": produccion.fecha_vencimiento,
                "valor_lote": 0,
                "ordenes": [],
            }

        resumen = resumenes[clave]
        resumen["cantidad"] += produccion.cantidad
        resumen["valor_lote"] += produccion.valor_lote
        if produccion.orden and produccion.orden not in resumen["ordenes"]:
            resumen["ordenes"].append(produccion.orden)

    return list(resumenes.values())


def generar_lote(codigo_producto, fecha_objeto):
    """Usa un único lote diario por producto: fecha más sufijo del código."""
    return fecha_objeto.strftime("%y%m%d") + codigo_producto[-2:]
