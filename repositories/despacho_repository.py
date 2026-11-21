from data.data import despachos, guardar

def listar():
    return despachos

def agregar(despacho):
    despachos.append(despacho)
    guardar()

def buscar_por_cuenta(numero_cuenta):
    numero_buscado = str(numero_cuenta).strip().upper()
    resultados = []

    for despacho in despachos:
        if str(despacho["cuenta_cobro"]).strip().upper() == numero_buscado:
            resultados.append(despacho)

    return resultados
