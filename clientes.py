"""Adaptadores temporales para el flujo de cuentas de cobro aún no migrado."""

from controllers.cliente_controller import mostrar_clientes, registrar_cliente
from services import cliente_service


def buscar_cliente_por_nit(nit):
    cliente = cliente_service.buscar_por_nit(nit)
    return cliente.a_diccionario() if cliente else None


def buscar_cliente_por_id(cliente_id):
    cliente = cliente_service.buscar_por_id(cliente_id)
    return cliente.a_diccionario() if cliente else None
