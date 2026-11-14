from data.data import cuentas_cobro, guardar

def listar():
    return cuentas_cobro

def agregar(cuenta_cobro):
    cuentas_cobro.append(cuenta_cobro)
    guardar()

