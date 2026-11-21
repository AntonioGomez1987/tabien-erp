"""Adaptadores temporales para conservar los imports del módulo histórico."""

from controllers.despacho_controller import (
    buscar_despachos_por_cuenta,
    mostrar_despachos,
)
from models.despacho import Despacho
from services import despacho_service
from services.despacho_service import registrar_despacho
from views import despacho_view


def obtener_lote_etiqueta(numero_cuenta):
    despacho = despacho_service.obtener_lote_etiqueta(numero_cuenta)
    return despacho.a_diccionario() if despacho else None


def mostrar_etiqueta(despacho):
    if despacho is None:
        print("No existe esa cuenta de cobro.")
        return
    if isinstance(despacho, dict):
        despacho = Despacho.desde_diccionario(despacho)
    despacho_view.mostrar_etiqueta(despacho)
