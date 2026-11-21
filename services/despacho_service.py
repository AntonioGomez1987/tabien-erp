from repositories import despacho_repository


def registrar_despacho(cuenta_cobro, producto, lote, cantidad_despachada, fecha_despacho=None):
    """Registra la salida de un lote asociada a una cuenta de cobro."""
    despacho = {
        "cuenta_cobro": cuenta_cobro["consecutivo"],
        "fecha": fecha_despacho or cuenta_cobro["fecha"],
        "codigo": producto["codigo"],
        "nombre": producto["nombre"],
        "cliente": cuenta_cobro["cliente"]["razon_social"],
        "lote": lote["lote"],
        "cantidad_despachada": cantidad_despachada,
        "fecha_fabricacion": lote["fecha_fabricacion"],
        "fecha_vencimiento": lote["fecha_vencimiento"],
    }
    despacho_repository.agregar(despacho)
