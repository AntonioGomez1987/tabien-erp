from models.despacho import Despacho
from repositories import despacho_repository


def registrar_despacho(
    cuenta_cobro,
    producto,
    lote,
    cantidad_despachada,
    fecha_despacho=None,
):
    """Registra la salida de un lote asociada a una cuenta de cobro."""
    despacho = Despacho(
        cuenta_cobro=cuenta_cobro["consecutivo"],
        fecha=fecha_despacho or cuenta_cobro["fecha"],
        codigo=producto["codigo"],
        nombre=producto["nombre"],
        cliente=cuenta_cobro["cliente"]["razon_social"],
        lote=lote["lote"],
        cantidad_despachada=cantidad_despachada,
        fecha_fabricacion=lote["fecha_fabricacion"],
        fecha_vencimiento=lote["fecha_vencimiento"],
    )
    despacho_repository.agregar(despacho.a_diccionario())
    return despacho


def listar_despachos():
    return [
        Despacho.desde_diccionario(registro)
        for registro in despacho_repository.listar()
    ]


def buscar_por_cuenta(numero_cuenta):
    return [
        Despacho.desde_diccionario(registro)
        for registro in despacho_repository.buscar_por_cuenta(numero_cuenta)
    ]


def obtener_lote_etiqueta(numero_cuenta):
    despachos = buscar_por_cuenta(numero_cuenta)
    return despachos[-1] if despachos else None
