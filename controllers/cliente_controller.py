from services import cliente_service
from views import cliente_view


def registrar_cliente():
    datos = cliente_view.solicitar_datos_cliente()

    try:
        cliente = cliente_service.registrar_cliente(datos)
    except ValueError as error:
        cliente_view.mostrar_error(str(error))
        return

    cliente_view.mostrar_cliente_registrado(cliente)


def mostrar_clientes():
    clientes = cliente_service.listar_clientes()
    cliente_view.mostrar_clientes(clientes)
