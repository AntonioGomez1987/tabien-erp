from services import despacho_service
from views import despacho_view


def mostrar_despachos():
    despachos = despacho_service.listar_despachos()
    despacho_view.mostrar_despachos(despachos)


def buscar_despachos_por_cuenta():
    numero_cuenta = despacho_view.solicitar_numero_cuenta()
    despachos = despacho_service.buscar_por_cuenta(numero_cuenta)
    if not despachos:
        despacho_view.mostrar_cuenta_sin_despachos(numero_cuenta)
        return

    despacho_view.mostrar_despachos_encontrados(despachos)
    while True:
        seleccion = despacho_view.solicitar_despacho_para_etiqueta(len(despachos))
        if seleccion == "0":
            return
        try:
            indice = int(seleccion)
            if not 1 <= indice <= len(despachos):
                raise ValueError
        except ValueError:
            despacho_view.mostrar_error("Seleccione un número válido de la lista.")
            continue
        despacho_view.mostrar_etiqueta(despachos[indice - 1])
        return
