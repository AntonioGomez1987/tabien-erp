from services import pendiente_service, produccion_service
from views import produccion_view


def registrar_produccion():
    while True:
        datos = produccion_view.solicitar_datos_produccion()
        try:
            (
                produccion,
                cantidad_para_inventario,
                asignaciones,
            ) = produccion_service.registrar_produccion(datos)
        except ValueError as error:
            produccion_view.mostrar_error(str(error))
        else:
            produccion_view.mostrar_resultado(produccion, cantidad_para_inventario)
            if asignaciones:
                if produccion_view.preguntar_entrega_pendientes(asignaciones):
                    fecha_entrega = produccion_view.solicitar_fecha_entrega()
                    try:
                        pendiente_service.registrar_entregas(asignaciones, fecha_entrega)
                    except ValueError as error:
                        produccion_view.mostrar_error(str(error))
                    else:
                        produccion_view.mostrar_entrega_registrada(asignaciones, fecha_entrega)
                else:
                    produccion_view.mostrar_pendientes_listos(asignaciones)

        if not produccion_view.preguntar_otra_produccion():
            return


def mostrar_producciones():
    resumenes = produccion_service.listar_resumenes_diarios()
    produccion_view.mostrar_resumenes_diarios(resumenes)
