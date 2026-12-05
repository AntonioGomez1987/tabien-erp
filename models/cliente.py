from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Sede:
    """Una ubicación del cliente donde se pueden entregar pedidos."""

    nombre: str
    direccion: str
    telefono: str = ""

    def __post_init__(self):
        object.__setattr__(self, "nombre", self.nombre.strip())
        object.__setattr__(self, "direccion", self.direccion.strip())
        object.__setattr__(self, "telefono", self.telefono.strip())

        if not self.nombre:
            raise ValueError("El nombre de la sede es obligatorio.")


@dataclass(frozen=True)
class Cliente:
    """Cliente comercial y las sedes relacionadas con él."""

    id: int
    razon_social: str
    nit: str
    telefono: str
    correo: str
    nombre_contacto: str
    sedes: tuple[Sede, ...]

    def __post_init__(self):
        object.__setattr__(self, "razon_social", self.razon_social.strip())
        object.__setattr__(self, "nit", (self.nit or "").strip())
        object.__setattr__(self, "telefono", self.telefono.strip())
        object.__setattr__(self, "correo", self.correo.strip())
        object.__setattr__(self, "nombre_contacto", self.nombre_contacto.strip())

        if not self.razon_social:
            raise ValueError("El nombre o razón social es obligatorio.")
        if not self.sedes:
            raise ValueError("El cliente debe tener al menos una sede.")

    def a_diccionario(self):
        """Convierte el modelo anidado a diccionarios que se pueden guardar en JSON."""
        datos = asdict(self)
        datos["sedes"] = list(datos["sedes"])
        return datos

    @classmethod
    def desde_diccionario(cls, datos):
        return cls(
            id=int(datos["id"]),
            razon_social=datos["razon_social"],
            nit=datos["nit"],
            telefono=datos.get("telefono", ""),
            correo=datos.get("correo", ""),
            nombre_contacto=datos.get("nombre_contacto", ""),
            sedes=tuple(
                Sede(
                    nombre=sede["nombre"],
                    direccion=sede.get("direccion", ""),
                    telefono=sede.get("telefono", ""),
                )
                for sede in datos.get("sedes", [])
            ),
        )
