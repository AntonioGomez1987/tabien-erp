from datetime import datetime, timedelta

from models.produccion import Produccion
from repositories import produccion_repository
from services import (
    inventario_service,
    pendiente_service,
    producto_service,
    despacho_service,
)
from services.excepciones import RecursoNoEncontradoError, ConflictoError
from utils.fechas import normalizar_fecha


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

    fecha = normalizar_fecha(datos.get("fecha", ""), "La fecha de producción")
    fecha_objeto = datetime.strptime(fecha, "%d/%m/%Y")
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

def listar_producciones():
    """Lista registros individuales; conserva el ID para poder editarlos."""
    return produccion_repository.listar()


def obtener_produccion(produccion_id):
    registro = produccion_repository.buscar_por_id(produccion_id)
    if registro is None:
        raise RecursoNoEncontradoError(
            f"No existe una producción con el ID {produccion_id}."
        )
    return registro


def editar_produccion(produccion_id, datos):
    """Edita cantidad, orden o fecha si el lote todavía no tuvo movimientos."""
    actual = obtener_produccion(produccion_id)
    try:
        cantidad = int(datos.get("cantidad", actual["cantidad"]))
    except (TypeError, ValueError) as error:
        raise ValueError("La cantidad debe ser un número entero.") from error
    if cantidad <= 0:
        raise ValueError("La cantidad debe ser mayor que cero.")

    orden = str(datos.get("orden", actual["orden"])).strip()
    if len(orden) > 40:
        raise ValueError("La orden no puede superar 40 caracteres.")

    fecha = normalizar_fecha(
        datos.get("fecha_fabricacion", actual["fecha_fabricacion"]),
        "La fecha de producción",
    )
    fecha_objeto = datetime.strptime(fecha, "%d/%m/%Y")
    fecha_anterior = datetime.strptime(actual["fecha_fabricacion"], "%d/%m/%Y")
    vencimiento_anterior = datetime.strptime(actual["fecha_vencimiento"], "%d/%m/%Y")
    dias_vida = (vencimiento_anterior - fecha_anterior).days
    if dias_vida < 0:
        raise ConflictoError("La fecha de vencimiento guardada es anterior a fabricación.")

    lote_anterior = actual["lote"]
    lote_nuevo = generar_lote(actual["codigo"], fecha_objeto)
    lotes_afectados = {lote_anterior, lote_nuevo}

    if any(
        despacho.codigo.strip().upper() == actual["codigo"].strip().upper()
        and despacho.lote in lotes_afectados
        for despacho in despacho_service.listar_despachos()
    ):
        raise ConflictoError(
            "No se puede editar: este lote ya tiene despachos registrados."
        )

    for pendiente in pendiente_service.listar_pendientes():
        if pendiente.codigo.strip().upper() != actual["codigo"].strip().upper():
            continue
        if any(asignacion.lote in lotes_afectados for asignacion in pendiente.lotes_listos):
            raise ConflictoError(
                "No se puede editar: este lote está reservado para un pedido. "
                "Primero debe corregirse la asignación del pedido."
            )

    try:
        valor_unitario = int(actual["valor_lote"]) // int(actual["cantidad"])
    except (ZeroDivisionError, TypeError, ValueError) as error:
        raise ConflictoError("El valor guardado para esta producción no es válido.") from error
    if valor_unitario * int(actual["cantidad"]) != int(actual["valor_lote"]):
        raise ConflictoError(
            "No se puede editar: el valor histórico no se divide exactamente por la cantidad."
        )

    cambios = {
        "orden": orden,
        "cantidad": cantidad,
        "fecha_fabricacion": fecha_objeto.date(),
        "lote": lote_nuevo,
        "fecha_vencimiento": (fecha_objeto + timedelta(days=dias_vida)).date(),
        "valor_lote": valor_unitario * cantidad,
    }
    registro = produccion_repository.editar_y_ajustar_inventario(produccion_id, cambios)
    if registro is None:
        raise RecursoNoEncontradoError(
            f"No existe una producción con el ID {produccion_id}."
        )
    return registro

def generar_lote(codigo_producto, fecha_objeto):
    """Usa un único lote diario por producto: fecha más sufijo del código."""
    return fecha_objeto.strftime("%y%m%d") + codigo_producto[-2:]
