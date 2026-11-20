from models.pedido_pendiente import PedidoPendiente
from repositories import pendiente_repository


def registrar_pendiente(cuenta_cobro, producto, cantidad_pendiente):
    pendiente = PedidoPendiente(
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


def completar_pendientes(codigo, cantidad_producida):
    codigo = str(codigo).strip().upper()
    cantidad_restante = int(cantidad_producida)
    if cantidad_restante < 0:
        raise ValueError("La cantidad producida no puede ser negativa.")

    for registro in pendiente_repository.buscar_por_codigo(codigo):
        pendiente = PedidoPendiente.desde_diccionario(registro)
        if pendiente.estado == "Completado" or pendiente.cantidad_pendiente == 0:
            continue
        if cantidad_restante == 0:
            break

        actualizado, cantidad_restante = pendiente.atender(cantidad_restante)
        registro.update(actualizado.a_diccionario())
        pendiente_repository.guardar_cambios()

    return cantidad_restante
