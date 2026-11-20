from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class LoteInventario:
    """Cantidad disponible de un producto asociada a un lote y sus fechas."""

    codigo: str
    cantidad: int
    lote: str
    fecha_fabricacion: str
    fecha_vencimiento: str

    def __post_init__(self):
        object.__setattr__(self, "codigo", self.codigo.strip().upper())
        object.__setattr__(self, "cantidad", int(self.cantidad))
        object.__setattr__(self, "lote", self.lote.strip())
        object.__setattr__(self, "fecha_fabricacion", self.fecha_fabricacion.strip())
        object.__setattr__(self, "fecha_vencimiento", self.fecha_vencimiento.strip())

        if not self.codigo:
            raise ValueError("El código de producto es obligatorio para el lote.")
        if self.cantidad < 0:
            raise ValueError("La cantidad del lote no puede ser negativa.")
        if not self.lote:
            raise ValueError("El número de lote es obligatorio.")
        if not self.fecha_fabricacion or not self.fecha_vencimiento:
            raise ValueError("El lote debe tener fecha de fabricación y vencimiento.")

    def a_diccionario(self):
        return asdict(self)

    @classmethod
    def desde_diccionario(cls, datos):
        return cls(
            codigo=datos["codigo"],
            cantidad=datos["cantidad"],
            lote=datos["lote"],
            fecha_fabricacion=datos.get("fecha_fabricacion", ""),
            fecha_vencimiento=datos["fecha_vencimiento"],
        )
