from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Produccion:
    """Un registro de producción asociado a una orden y un lote."""

    orden: str
    codigo: str
    nombre: str
    cantidad: int
    fecha_fabricacion: str
    lote: str
    fecha_vencimiento: str
    valor_lote: int

    def __post_init__(self):
        for campo in (
            "orden",
            "codigo",
            "nombre",
            "fecha_fabricacion",
            "lote",
            "fecha_vencimiento",
        ):
            object.__setattr__(self, campo, getattr(self, campo).strip())
        object.__setattr__(self, "codigo", self.codigo.upper())
        object.__setattr__(self, "cantidad", int(self.cantidad))
        object.__setattr__(self, "valor_lote", int(self.valor_lote))

        if not self.codigo or not self.nombre or not self.lote:
            raise ValueError("Producto y lote son obligatorios para registrar producción.")
        if self.cantidad <= 0:
            raise ValueError("La cantidad producida debe ser mayor que cero.")
        if self.valor_lote < 0:
            raise ValueError("El valor de producción no puede ser negativo.")

    def a_diccionario(self):
        return asdict(self)

    @classmethod
    def desde_diccionario(cls, datos):
        return cls(
            orden=str(datos.get("orden", "")),
            codigo=str(datos["codigo"]),
            nombre=str(datos["nombre"]),
            cantidad=datos["cantidad"],
            fecha_fabricacion=str(datos["fecha_fabricacion"]),
            lote=str(datos["lote"]),
            fecha_vencimiento=str(datos["fecha_vencimiento"]),
            valor_lote=datos["valor_lote"],
        )
