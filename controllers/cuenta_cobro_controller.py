from services import cliente_service, cuenta_cobro_service, producto_service
from views import cuenta_cobro_view


def registrar_cuenta_cobro():
    clientes = cliente_service.listar_clientes()
    productos = producto_service.listar_productos()
    if not clientes:
        cuenta_cobro_view.mostrar_error("Primero debe registrar al menos un cliente.")
        return
    if not productos:
        cuenta_cobro_view.mostrar_error("No hay productos disponibles para vender.")
        return

    cuenta_cobro_view.mostrar_clientes(clientes)
    cliente = _seleccionar_cliente()
    if cliente is None:
        return

    cuenta_cobro_view.mostrar_sedes(cliente)
    datos = {
        "fecha": cuenta_cobro_view.solicitar_fecha(),
        "cliente_id": cliente.id,
        "sede": cuenta_cobro_view.solicitar_numero_sede(),
        "productos": cuenta_cobro_view.solicitar_productos(productos),
        "valor_domicilio": cuenta_cobro_view.solicitar_valor_domicilio(),
        "forma_pago": _seleccionar_forma_pago(),
    }

    try:
        cuenta = cuenta_cobro_service.preparar_cuenta_cobro(datos)
    except ValueError as error:
        cuenta_cobro_view.mostrar_error(str(error))
        return

    cuenta_cobro_view.mostrar_resumen(cuenta)
    if not cuenta_cobro_view.confirmar_guardado():
        cuenta_cobro_view.mostrar_operacion_cancelada()
        return

    try:
        resultados = cuenta_cobro_service.registrar_cuenta_cobro(cuenta)
    except ValueError as error:
        cuenta_cobro_view.mostrar_error(str(error))
        return
    cuenta_cobro_view.mostrar_cuenta_registrada(cuenta, resultados)


def _seleccionar_cliente():
    while True:
        id_cliente = cuenta_cobro_view.solicitar_id_cliente()
        try:
            cliente = cliente_service.buscar_por_id(int(id_cliente))
        except ValueError:
            cliente = None
        if cliente is not None:
            return cliente
        cuenta_cobro_view.mostrar_error("Cliente no encontrado. Verifique el ID e intente de nuevo.")


def _seleccionar_forma_pago():
    while True:
        opcion = cuenta_cobro_view.solicitar_forma_pago(cuenta_cobro_service.FORMAS_PAGO)
        try:
            indice = int(opcion) - 1
        except ValueError:
            indice = -1
        if 0 <= indice < len(cuenta_cobro_service.FORMAS_PAGO):
            return cuenta_cobro_service.FORMAS_PAGO[indice]
        cuenta_cobro_view.mostrar_error("Seleccione un número de forma de pago válido.")
