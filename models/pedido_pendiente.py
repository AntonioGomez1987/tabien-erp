from dataclasses import asdict, dataclass, replace


ESTADOS_VALIDOS = {"Pendiente", "Parcial", "Completado"}


@dataclass(frozen=True)
class PedidoPendiente:
    """Unidades de un producto de una cuenta que aún deben entregarse."""

    cuenta_cobro: str
    codigo: str
    nombre: str
    cantidad_pendiente: int
    cliente: str
    fecha: str
    estado: str = "Pendiente"

    def __post_init__(self):
        object.__setattr__(self, "cuenta_cobro", self.cuenta_cobro.strip())
        object.__setattr__(self, "codigo", self.codigo.strip().upper())
        object.__setattr__(self, "nombre", self.nombre.strip())
        object.__setattr__(self, "cantidad_pendiente", int(self.cantidad_pendiente))
        object.__setattr__(self, "cliente", self.cliente.strip())
        object.__setattr__(self, "fecha", self.fecha.strip())

        if not self.cuenta_cobro:
            raise ValueError("El número de cuenta de cobro es obligatorio.")
        if not self.codigo or not self.nombre:
            raise ValueError("El código y nombre del producto son obligatorios.")
        if self.cantidad_pendiente < 0:
            raise ValueError("La cantidad pendiente no puede ser negativa.")
        if self.estado not in ESTADOS_VALIDOS:
            raise ValueError(f"Estado de pendiente no válido: {self.estado}.")

    def atender(self, cantidad_producida):
        """Devuelve el pendiente actualizado y las unidades de producción sobrantes."""
        cantidad_producida = int(cantidad_producida)
        if cantidad_producida < 0:
            raise ValueError("La cantidad producida no puede ser negativa.")

        if self.estado == "Completado" or cantidad_producida == 0:
            return self, cantidad_producida

        atendida = min(self.cantidad_pendiente, cantidad_producida)
        nueva_cantidad = self.cantidad_pendiente - atendida
        nuevo_estado = "Completado" if nueva_cantidad == 0 else "Parcial"
        actualizado = replace(
            self,
            cantidad_pendiente=nueva_cantidad,
            estado=nuevo_estado,
        )
        sobrante = cantidad_producida - atendida
        return actualizado, sobrante

    def a_diccionario(self):
        return asdict(self)

    @classmethod
    def desde_diccionario(cls, datos):
        return cls(
            cuenta_cobro=datos["cuenta_cobro"],
            codigo=datos["codigo"],
            nombre=datos["nombre"],
            cantidad_pendiente=datos["cantidad_pendiente"],
            cliente=datos.get("cliente", ""),
            fecha=datos.get("fecha", ""),
            estado=datos.get("estado", "Pendiente"),
        )
