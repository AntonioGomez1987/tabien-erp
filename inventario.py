"""Adaptadores de compatibilidad para imports antiguos de inventario."""

from controllers.inventario_controller import mostrar_inventario, mostrar_stock_productos
from services import inventario_service


def registrar_entrada_inventario(entrada_inventario):
    return inventario_service.registrar_entrada(entrada_inventario)


def registrar_salida_inventario():
    print("Salida de inventario")


def descontar_inventario(cuenta_cobro, producto):
    return inventario_service.descontar_inventario(cuenta_cobro, producto)


def calcular_stock_producto(codigo):
    return inventario_service.calcular_stock(codigo)
