"""Funciones de consulta conservadas para los módulos aún no migrados."""

from services import producto_service

def buscar_producto_por_codigo(codigo):
    producto = producto_service.buscar_por_codigo(codigo)
    return producto.a_diccionario() if producto else None

def buscar_producto_id(id):
    producto = producto_service.buscar_por_id(id)
    return producto.a_diccionario() if producto else None
