from dataclasses import replace
from datetime import datetime

from models.pedido_pendiente import PedidoPendiente
from repositories import pendiente_repository
from services import despacho_service


def registrar_pendiente(cuenta_cobro, producto, cantidad_pendiente):
    pendiente = PedidoPendiente(
        id=pendiente_repository.siguiente_id(),
        cuenta_cobro=str(cuenta_cobro["consecutivo"]),
        codigo=str(producto["codigo"]),
        nombre=str(producto["nombre"]),
        cantidad_pendiente=int(cantidad_pendiente),
        cliente=str(cuenta_cobro["cliente"]["razon_social"]),
        fecha=str(cuenta_cobro["fecha"]),
    )
    if pendiente.cantidad_pendiente == 0:
        raise ValueError("Un pedido pendiente debe tener al menos una unidad.")
    pendiente_repository.agregar(pendiente.a_diccionario())
    return pendiente


def listar_pendientes():
    return [
        PedidoPendiente.desde_diccionario(registro)
        for registro in pendiente_repository.listar()
    ]


def buscar_por_codigo(codigo):
    return [
        PedidoPendiente.desde_diccionario(registro)
        for registro in pendiente_repository.buscar_por_codigo(str(codigo))
    ]


def asignar_produccion(codigo, datos_lote, cantidad_producida):
    """Reserva la producción para pedidos FIFO y devuelve saldo y asignaciones."""
    codigo = str(codigo).strip().upper()
    cantidad_restante = int(cantidad_producida)
    if cantidad_restante < 0:
        raise ValueError("La cantidad producida no puede ser negativa.")

    asignaciones = []
    for registro in pendiente_repository.buscar_por_codigo(codigo):
        pendiente = PedidoPendiente.desde_diccionario(registro)
        if pendiente.cantidad_pendiente == 0 or cantidad_restante == 0:
            continue

        cantidad_asignada = min(pendiente.cantidad_pendiente, cantidad_restante)
        actualizado = pendiente.reservar_produccion(datos_lote, cantidad_asignada)
        if actualizado.id is None:
            actualizado = replace(actualizado, id=pendiente_repository.siguiente_id())
        registro.update(actualizado.a_diccionario())
        pendiente_repository.guardar_cambios()
        asignaciones.append(
            {
                "pendiente_id": actualizado.id,
                "cuenta_cobro": actualizado.cuenta_cobro,
                "codigo": actualizado.codigo,
                "nombre": actualizado.nombre,
                "cliente": actualizado.cliente,
                "fecha": actualizado.fecha,
                "lote": datos_lote["lote"],
                "fecha_fabricacion": datos_lote["fecha_fabricacion"],
                "fecha_vencimiento": datos_lote["fecha_vencimiento"],
                "cantidad": cantidad_asignada,
            }
        )
        cantidad_restante -= cantidad_asignada

    return cantidad_restante, asignaciones


def registrar_entregas(asignaciones, fecha_despacho):
    """Registra despachos de lotes reservados y descuenta el saldo listo."""
    try:
        fecha_normalizada = datetime.strptime(
            fecha_despacho.strip(), "%d/%m/%Y"
        ).strftime("%d/%m/%Y")
    except (AttributeError, ValueError) as error:
        raise ValueError("La fecha de entrega debe tener el formato DD/MM/AAAA.") from error

    for asignacion in asignaciones:
        registro = pendiente_repository.buscar_por_id(asignacion["pendiente_id"])
        if registro is None:
            raise ValueError("No se encontró el pedido pendiente reservado para entregar.")
        pendiente = PedidoPendiente.desde_diccionario(registro)
        datos_lote = {
            "lote": asignacion["lote"],
            "fecha_fabricacion": asignacion["fecha_fabricacion"],
            "fecha_vencimiento": asignacion["fecha_vencimiento"],
        }
        actualizado = pendiente.registrar_entrega(asignacion["lote"], asignacion["cantidad"])
        cuenta = {
            "consecutivo": asignacion["cuenta_cobro"],
            "fecha": fecha_normalizada,
            "cliente": {"razon_social": asignacion["cliente"]},
        }
        producto = {"codigo": asignacion["codigo"], "nombre": asignacion["nombre"]}
        despacho_service.registrar_despacho(
            cuenta,
            producto,
            datos_lote,
            asignacion["cantidad"],
            fecha_despacho=fecha_normalizada,
        )
        registro.update(actualizado.a_diccionario())
        pendiente_repository.guardar_cambios()
