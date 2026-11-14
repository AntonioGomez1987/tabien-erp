from services import producto_service
from views import producto_view


def registrar_producto():
    datos = producto_view.solicitar_datos_producto()
    if not producto_view.confirmar_datos_producto(datos):
        return

    try:
        producto = producto_service.registrar_producto(datos)
    except ValueError as error:
        producto_view.mostrar_error(str(error))
        return

    producto_view.mostrar_producto_registrado(producto)


def mostrar_productos():
    productos = producto_service.listar_productos()
    producto_view.mostrar_productos(productos)
