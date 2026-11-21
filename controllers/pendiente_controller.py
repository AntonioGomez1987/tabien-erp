from datetime import date

from services import pendiente_service
from views import pendiente_view


def mostrar_pendientes():
    pendientes = pendiente_service.listar_pendientes()
    pendiente_view.mostrar_pendientes(pendientes)


def entregar_pedidos_listos():
    while True:
        lotes_listos = pendiente_service.listar_lotes_listos()
        if not lotes_listos:
            pendiente_view.mostrar_sin_pedidos_listos()
            return

        pendiente_view.mostrar_lotes_listos(lotes_listos)
        seleccion = pendiente_view.solicitar_seleccion_entrega(len(lotes_listos))
        if seleccion == "0":
            return

        try:
            indice = int(seleccion)
            if not 1 <= indice <= len(lotes_listos):
                raise ValueError
            asignacion = lotes_listos[indice - 1]
        except ValueError:
            pendiente_view.mostrar_error_entrega("Seleccione un número válido de la lista.")
            continue

        try:
            cantidad = int(pendiente_view.solicitar_cantidad_entrega())
            fecha = pendiente_view.solicitar_fecha_entrega(
                date.today().strftime("%d/%m/%Y")
            )
            pendiente_service.registrar_entrega_lista(
                asignacion["pendiente_id"],
                asignacion["lote"],
                cantidad,
                fecha,
            )
        except ValueError as error:
            pendiente_view.mostrar_error_entrega(str(error))
            continue

        pendiente_view.mostrar_entrega_confirmada(asignacion, cantidad, fecha)
        if not pendiente_view.preguntar_otra_entrega():
            return
