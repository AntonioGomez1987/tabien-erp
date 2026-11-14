from data.data import despachos, guardar

def listar():
    return despachos

def agregar(despacho):
    despachos.append(despacho)
    guardar()

def buscar_por_cuenta(numero_cuenta):
    resultados = []

    for despacho in despachos:
        if despacho["cuenta_cobro"] == numero_cuenta:
            resultados.append(despacho)

    return resultados
