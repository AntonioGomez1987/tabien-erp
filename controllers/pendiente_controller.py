from services import pendiente_service
from views import pendiente_view


def mostrar_pendientes():
    pendientes = pendiente_service.listar_pendientes()
    pendiente_view.mostrar_pendientes(pendientes)
