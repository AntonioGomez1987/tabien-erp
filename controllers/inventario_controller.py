from services import inventario_service
from views import inventario_view


def mostrar_inventario():
    lotes = inventario_service.listar_lotes()
    inventario_view.mostrar_inventario(lotes)


def mostrar_stock_productos():
    productos = inventario_service.listar_stock_productos()
    inventario_view.mostrar_stock_productos(productos)
