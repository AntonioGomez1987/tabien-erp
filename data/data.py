from data.storage import cargar_datos, guardar_datos


_datos_iniciales = {
    "productos": [

    {
        "id": 1,
        "codigo": "ET001",
        "nombre": "Empanada Capress",
        "precio": 3400,
        "dias_vencimiento": 50
    },

    {
        "id": 2,
        "codigo": "EC002",
        "nombre": "Empanada Carne",
        "precio": 3900,
        "dias_vencimiento": 50
    },

    {
        "id": 3,
        "codigo": "EP003",
        "nombre": "Empanada Pollo",
        "precio": 3900,
        "dias_vencimiento": 50
    }

    ],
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
