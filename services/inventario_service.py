from models.lote_inventario import LoteInventario
from repositories import inventario_repository, producto_repository
from services import despacho_service


def registrar_entrada(entrada_inventario):
    lote = LoteInventario.desde_diccionario(entrada_inventario)
    if lote.cantidad <= 0:
        raise ValueError("La entrada de inventario debe tener una cantidad mayor que cero.")
    inventario_repository.agregar(lote.a_diccionario())
    return lote


def listar_lotes():
    return [
        LoteInventario.desde_diccionario(registro)
        for registro in inventario_repository.listar()
    ]


def calcular_stock(codigo):
    lotes = inventario_repository.listar_por_codigo(str(codigo).strip().upper())
    return sum(int(lote["cantidad"]) for lote in lotes)


def listar_stock_productos():
    return [
        {
            "codigo": producto["codigo"],
            "nombre": producto["nombre"],
            "stock": calcular_stock(producto["codigo"]),
        }
        for producto in producto_repository.listar()
    ]


def descontar_inventario(cuenta_cobro, producto):
    """Despacha desde los lotes en orden de entrada y devuelve lo que no alcanzó."""
    codigo = str(producto["codigo"]).strip().upper()
    try:
        cantidad_pendiente = int(producto["cantidad"])
    except (TypeError, ValueError) as error:
        raise ValueError("La cantidad a despachar debe ser un número entero.") from error

    if cantidad_pendiente <= 0:
        raise ValueError("La cantidad a despachar debe ser mayor que cero.")

    for lote in inventario_repository.listar_por_codigo(codigo):
        cantidad_disponible = int(lote["cantidad"])
        if cantidad_disponible <= 0:
            continue

        cantidad_despachada = min(cantidad_disponible, cantidad_pendiente)
        despacho_service.registrar_despacho(
            cuenta_cobro,
            producto,
            lote,
            cantidad_despachada,
        )
        inventario_repository.actualizar_cantidad(
            lote["id"], cantidad_disponible - cantidad_despachada
        )
        cantidad_pendiente -= cantidad_despachada

        if cantidad_pendiente == 0:
            break

    return cantidad_pendiente
