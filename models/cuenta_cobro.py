from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class DetalleCuentaCobro:
    """Producto vendido en una cuenta, con su precio al momento de la venta."""

    codigo: str
    nombre: str
    cantidad: int
    precio: int
    subtotal: int

    def __post_init__(self):
        object.__setattr__(self, "codigo", self.codigo.strip().upper())
        object.__setattr__(self, "nombre", self.nombre.strip())
        object.__setattr__(self, "cantidad", int(self.cantidad))
        object.__setattr__(self, "precio", int(self.precio))
        object.__setattr__(self, "subtotal", int(self.subtotal))
        if self.cantidad <= 0:
            raise ValueError("La cantidad de cada producto debe ser mayor que cero.")
        if self.precio < 0 or self.subtotal != self.cantidad * self.precio:
            raise ValueError("El subtotal del producto no coincide con cantidad por precio.")

    def a_diccionario(self):
        return asdict(self)


@dataclass(frozen=True)
class CuentaCobro:
    """Documento de venta y sus datos de cliente, sede y productos."""

    consecutivo: str
    fecha: str
    cliente: dict
    sede: dict
    productos: tuple[DetalleCuentaCobro, ...]
    forma_pago: str
    valor_domicilio: int
    total: int

    def __post_init__(self):
        object.__setattr__(self, "consecutivo", self.consecutivo.strip().upper())
        object.__setattr__(self, "fecha", self.fecha.strip())
        object.__setattr__(self, "forma_pago", self.forma_pago.strip())
        object.__setattr__(self, "valor_domicilio", int(self.valor_domicilio))
        object.__setattr__(self, "total", int(self.total))
        if not self.consecutivo or not self.fecha:
            raise ValueError("El consecutivo y la fecha son obligatorios.")
        if not self.productos:
            raise ValueError("La cuenta debe incluir al menos un producto.")
        if self.valor_domicilio < 0:
            raise ValueError("El valor del domicilio no puede ser negativo.")
        total_calculado = sum(producto.subtotal for producto in self.productos)
        total_calculado += self.valor_domicilio
        if self.total != total_calculado:
            raise ValueError("El total de la cuenta no coincide con sus productos y domicilio.")

    def a_diccionario(self):
        datos = asdict(self)
        datos["productos"] = [producto.a_diccionario() for producto in self.productos]
        return datos

    @classmethod
    def desde_diccionario(cls, datos):
        return cls(
            consecutivo=datos["consecutivo"],
            fecha=datos["fecha"],
            cliente=datos["cliente"],
            sede=datos["sede"],
            productos=tuple(
                DetalleCuentaCobro(**producto) for producto in datos["productos"]
            ),
            forma_pago=datos["forma_pago"],
            valor_domicilio=int(datos["valor_domicilio"]),
            total=int(datos["total"]),
        )
