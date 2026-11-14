from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Producto:
    """Representa un producto del catálogo y sus reglas básicas de validez."""

    id: int
    codigo: str
    nombre: str
    precio: int
    dias_vencimiento: int

    def __post_init__(self):
        object.__setattr__(self, "codigo", self.codigo.strip().upper())
        object.__setattr__(self, "nombre", self.nombre.strip())

        if not self.codigo:
            raise ValueError("El código del producto es obligatorio.")
        if not self.nombre:
            raise ValueError("El nombre del producto es obligatorio.")
        if self.precio <= 0:
            raise ValueError("El precio debe ser un número mayor que cero.")
        if self.dias_vencimiento <= 0:
            raise ValueError("Los días de vencimiento deben ser mayores que cero.")

    def a_diccionario(self):
        """Convierte el modelo a tipos simples que se pueden guardar como JSON."""
        return asdict(self)

    @classmethod
    def desde_diccionario(cls, datos):
        """Construye un Producto a partir de un registro del repositorio."""
        return cls(
            id=int(datos["id"]),
            codigo=datos["codigo"],
            nombre=datos["nombre"],
            precio=int(datos["precio"]),
            dias_vencimiento=int(datos["dias_vencimiento"]),
        )
