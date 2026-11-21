from data.data import cuentas_cobro, guardar

def listar():
    return cuentas_cobro

def agregar(cuenta_cobro):
    cuentas_cobro.append(cuenta_cobro)
    guardar()


def siguiente_consecutivo():
    """Conserva el consecutivo histórico y avanza desde la cuenta más reciente."""
    prefijo = "CDC"
    if not cuentas_cobro:
        return f"{prefijo}0415"

    ultimo = int(cuentas_cobro[-1]["consecutivo"][-4:])
    return f"{prefijo}{ultimo + 1:04d}"

