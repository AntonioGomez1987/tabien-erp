from data.storage import cargar_datos, guardar_datos


_datos_iniciales = {
    "productos": [],
    "clientes": [],
    "producciones": [],
    "inventario": [],
    "cuentas_cobro": [],
    "despachos": [],
    "pendientes": [],
}

_datos = cargar_datos(_datos_iniciales)

productos = _datos["productos"]
clientes = _datos["clientes"]
producciones = _datos["producciones"]
inventario = _datos["inventario"]
cuentas_cobro = _datos["cuentas_cobro"]
despachos = _datos["despachos"]
pendientes = _datos["pendientes"]


def guardar():
    guardar_datos(_datos)
