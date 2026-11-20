"""Adaptadores temporales usados por producción y cuentas de cobro."""

from controllers.pendiente_controller import mostrar_pendientes
from services import pendiente_service
from views import pendiente_view


def registrar_pendiente(cuenta_cobro, producto, cantidad_pendiente):
    pendiente = pendiente_service.registrar_pendiente(
        cuenta_cobro,
        producto,
        cantidad_pendiente,
    )
    pendiente_view.mostrar_pendiente_registrado(pendiente.cantidad_pendiente)


def buscar_pendientes_por_codigo(codigo):
    pendientes = pendiente_service.buscar_por_codigo(codigo)
    return [pendiente.a_diccionario() for pendiente in pendientes]


def completar_pendientes(codigo, cantidad):
    return pendiente_service.completar_pendientes(codigo, cantidad)
