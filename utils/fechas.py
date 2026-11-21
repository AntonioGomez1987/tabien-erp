import re
from datetime import datetime


_FORMATO_FECHA = re.compile(r"[0-9]{2}/[0-9]{2}/[0-9]{4}")


def normalizar_fecha(valor, nombre_campo="La fecha"):
    """Valida una fecha real escrita exactamente como DD/MM/AAAA."""
    fecha = str(valor).strip()
    if not _FORMATO_FECHA.fullmatch(fecha):
        raise ValueError(f"{nombre_campo} debe tener el formato DD/MM/AAAA.")
    try:
        datetime.strptime(fecha, "%d/%m/%Y")
    except ValueError as error:
        raise ValueError(f"{nombre_campo} no es una fecha válida.") from error
    return fecha
