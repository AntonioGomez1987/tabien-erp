from dataclasses import asdict, dataclass, replace


ESTADOS_VALIDOS = {"Pendiente", "Parcial", "Listo para entregar", "Completado"}


@dataclass(frozen=True)
class LoteListo:
    """Parte de un lote producida y reservada para un pedido."""

    lote: str
    fecha_fabricacion: str
    fecha_vencimiento: str
    cantidad: int

    def __post_init__(self):
        object.__setattr__(self, "lote", self.lote.strip())
        object.__setattr__(self, "fecha_fabricacion", self.fecha_fabricacion.strip())
        object.__setattr__(self, "fecha_vencimiento", self.fecha_vencimiento.strip())
        object.__setattr__(self, "cantidad", int(self.cantidad))
        if not self.lote:
            raise ValueError("El lote es obligatorio para reservar producto.")
        if self.cantidad <= 0:
            raise ValueError("La cantidad reservada debe ser mayor que cero.")

    def a_diccionario(self):
        return asdict(self)


@dataclass(frozen=True)
class PedidoPendiente:
    """Saldo de producción y entrega de una línea de cuenta de cobro."""

    cuenta_cobro: str
    codigo: str
    nombre: str
    cantidad_pendiente: int
    cliente: str
    fecha: str
    estado: str = "Pendiente"
    id: int | None = None
    lotes_listos: tuple[LoteListo, ...] = ()

    def __post_init__(self):
        object.__setattr__(self, "cuenta_cobro", self.cuenta_cobro.strip())
        object.__setattr__(self, "codigo", self.codigo.strip().upper())
        object.__setattr__(self, "nombre", self.nombre.strip())
        object.__setattr__(self, "cantidad_pendiente", int(self.cantidad_pendiente))
        object.__setattr__(self, "cliente", self.cliente.strip())
        object.__setattr__(self, "fecha", self.fecha.strip())
        if self.id is not None:
            object.__setattr__(self, "id", int(self.id))
        if not self.cuenta_cobro:
            raise ValueError("El número de cuenta de cobro es obligatorio.")
        if not self.codigo or not self.nombre:
            raise ValueError("El código y nombre del producto son obligatorios.")
        if self.cantidad_pendiente < 0:
            raise ValueError("La cantidad pendiente no puede ser negativa.")
        if self.estado not in ESTADOS_VALIDOS:
            raise ValueError(f"Estado de pendiente no válido: {self.estado}.")

    @property
    def cantidad_lista_para_entregar(self):
        return sum(lote.cantidad for lote in self.lotes_listos)

    def reservar_produccion(self, datos_lote, cantidad):
        cantidad = int(cantidad)
        if cantidad <= 0 or cantidad > self.cantidad_pendiente:
            raise ValueError("La cantidad reservada debe estar dentro del saldo pendiente.")

        nuevas_asignaciones = list(self.lotes_listos)
        lote_nuevo = LoteListo(
            lote=str(datos_lote["lote"]),
            fecha_fabricacion=str(datos_lote["fecha_fabricacion"]),
            fecha_vencimiento=str(datos_lote["fecha_vencimiento"]),
            cantidad=cantidad,
        )
        for indice, lote_existente in enumerate(nuevas_asignaciones):
            if lote_existente.lote == lote_nuevo.lote:
                nuevas_asignaciones[indice] = replace(
                    lote_existente,
                    cantidad=lote_existente.cantidad + cantidad,
                )
                break
        else:
            nuevas_asignaciones.append(lote_nuevo)

        saldo_pendiente = self.cantidad_pendiente - cantidad
        estado = calcular_estado(saldo_pendiente, nuevas_asignaciones)
        actualizado = replace(
            self,
            cantidad_pendiente=saldo_pendiente,
            estado=estado,
            lotes_listos=tuple(nuevas_asignaciones),
        )
        return actualizado

    def registrar_entrega(self, lote, cantidad):
        cantidad = int(cantidad)
        restantes = []
        cantidad_por_retirar = cantidad

        for lote_listo in self.lotes_listos:
            if lote_listo.lote != lote or cantidad_por_retirar == 0:
                restantes.append(lote_listo)
                continue

            if cantidad_por_retirar > lote_listo.cantidad:
                raise ValueError("La entrega supera la cantidad lista de ese lote.")
            cantidad_despachada = cantidad_por_retirar
            saldo_lote = lote_listo.cantidad - cantidad_despachada
            cantidad_por_retirar = 0
            if saldo_lote > 0:
                restantes.append(replace(lote_listo, cantidad=saldo_lote))

        if cantidad_por_retirar > 0:
            raise ValueError("No hay suficiente cantidad lista para registrar la entrega.")

        estado = calcular_estado(self.cantidad_pendiente, restantes)
        return replace(self, estado=estado, lotes_listos=tuple(restantes))

    def a_diccionario(self):
        datos = asdict(self)
        datos["lotes_listos"] = [lote.a_diccionario() for lote in self.lotes_listos]
        return datos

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
            id=datos.get("id"),
            lotes_listos=tuple(
                LoteListo(
                    lote=lote["lote"],
                    fecha_fabricacion=lote["fecha_fabricacion"],
                    fecha_vencimiento=lote["fecha_vencimiento"],
                    cantidad=lote["cantidad"],
                )
                for lote in datos.get("lotes_listos", [])
            ),
        )


def calcular_estado(cantidad_pendiente, lotes_listos):
    cantidad_lista = sum(lote.cantidad for lote in lotes_listos)
    if cantidad_pendiente == 0 and cantidad_lista == 0:
        return "Completado"
    if cantidad_pendiente == 0:
        return "Listo para entregar"
    if cantidad_lista > 0:
        return "Parcial"
    return "Pendiente"
