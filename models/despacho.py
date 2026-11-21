from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Despacho:
    """Salida de unidades de un lote asociada a una cuenta y un cliente."""

    cuenta_cobro: str
    fecha: str
    codigo: str
    nombre: str
    cliente: str
    lote: str
    cantidad_despachada: int
    fecha_fabricacion: str
    fecha_vencimiento: str

    def __post_init__(self):
        for campo in (
            "cuenta_cobro",
            "fecha",
            "codigo",
            "nombre",
            "cliente",
            "lote",
            "fecha_fabricacion",
            "fecha_vencimiento",
        ):
            object.__setattr__(self, campo, getattr(self, campo).strip())
        object.__setattr__(self, "codigo", self.codigo.upper())
        object.__setattr__(self, "cantidad_despachada", int(self.cantidad_despachada))
        if not self.cuenta_cobro or not self.codigo or not self.lote:
            raise ValueError(
                "La cuenta, el código y el lote son obligatorios para el despacho."
            )
        if self.cantidad_despachada <= 0:
            raise ValueError("La cantidad despachada debe ser mayor que cero.")

    def a_diccionario(self):
        return asdict(self)

    @classmethod
    def desde_diccionario(cls, datos):
        return cls(
            cuenta_cobro=datos["cuenta_cobro"],
            fecha=datos.get("fecha", ""),
            codigo=datos["codigo"],
            nombre=datos["nombre"],
            cliente=datos.get("cliente", ""),
            lote=datos["lote"],
            cantidad_despachada=datos["cantidad_despachada"],
            fecha_fabricacion=datos["fecha_fabricacion"],
            fecha_vencimiento=datos["fecha_vencimiento"],
        )
