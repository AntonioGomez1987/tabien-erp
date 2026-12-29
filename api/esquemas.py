"""Esquemas de entrada y salida para la API REST."""

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    model_validator,
)

from datetime import datetime

class EsquemaBase(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ProductoEntrada(EsquemaBase):
    codigo: str = Field(min_length=1, max_length=30, pattern=r"^[A-Za-z]+\d+[A-Za-z]*$")
    nombre: str = Field(min_length=1, max_length=150)
    precio: int = Field(gt=0)
    dias_vencimiento: int = Field(default=50, gt=0)

    @field_validator("codigo")
    @classmethod
    def normalizar_codigo(cls, valor):
        return valor.upper()

class ProduccionActualizacion(EsquemaBase):
    orden: str = Field(default="", max_length=40)
    cantidad: int = Field(gt=0)
    fecha_fabricacion: str = Field(pattern=r"^\d{2}/\d{2}/\d{4}$")

    @field_validator("fecha_fabricacion")
    @classmethod
    def validar_fecha_fabricacion(cls, valor):
        try:
            datetime.strptime(valor, "%d/%m/%Y")
        except ValueError as error:
            raise ValueError("La fecha debe ser válida y tener formato DD/MM/AAAA.") from error
        return valor


class ProduccionSalida(EsquemaBase):
    id: int
    orden: str
    codigo: str
    nombre: str
    cantidad: int
    fecha_fabricacion: str
    lote: str
    fecha_vencimiento: str
    valor_lote: int


class InventarioLoteSalida(EsquemaBase):
    codigo: str
    cantidad: int
    lote: str
    fecha_fabricacion: str
    fecha_vencimiento: str


class ProductoActualizacion(EsquemaBase):
    codigo: str | None = Field(default=None, min_length=1, max_length=30, pattern=r"^[A-Za-z]+\d+[A-Za-z]*$")
    nombre: str | None = Field(default=None, min_length=1, max_length=150)
    precio: int | None = Field(default=None, gt=0)
    dias_vencimiento: int | None = Field(default=None, gt=0)

    @field_validator("codigo")
    @classmethod
    def normalizar_codigo(cls, valor):
        return valor.upper() if valor is not None else valor

    @model_validator(mode="after")
    def validar_campos_enviados(self):
        if not self.model_fields_set:
            raise ValueError("Envía al menos un campo para actualizar.")
        if any(getattr(self, campo) is None for campo in self.model_fields_set):
            raise ValueError("Los campos enviados no pueden tener valor null.")
        return self


class ProductoSalida(EsquemaBase):
    model_config = ConfigDict(from_attributes=True, extra="forbid")

    id: int
    codigo: str
    nombre: str
    precio: int
    dias_vencimiento: int


class SedeEntrada(EsquemaBase):
    nombre: str = Field(min_length=1, max_length=150)
    direccion: str = Field(min_length=1, max_length=240)
    telefono: str = Field(default="", max_length=40)


class SedeActualizacion(EsquemaBase):
    nombre: str = Field(min_length=1, max_length=150)
    direccion: str = Field(min_length=1, max_length=240)
    telefono: str = Field(default="", max_length=40)


class SedeSalida(EsquemaBase):
    model_config = ConfigDict(from_attributes=True, extra="forbid")

    nombre: str
    direccion: str
    telefono: str


class ClienteEntrada(EsquemaBase):
    razon_social: str = Field(min_length=1, max_length=180)
    nit: str = Field(min_length=1, max_length=40)
    telefono: str = Field(default="", max_length=40)
    correo: EmailStr | None = None
    nombre_contacto: str = Field(default="", max_length=150)
    sedes: list[SedeEntrada] = Field(min_length=1)

    @field_validator("nit")
    @classmethod
    def validar_nit(cls, valor):
        if valor == "0":
            raise ValueError("El NIT debe ser válido.")
        return valor


class ClienteActualizacion(EsquemaBase):
    razon_social: str | None = Field(default=None, min_length=1, max_length=180)
    nit: str | None = Field(default=None, min_length=1, max_length=40)
    telefono: str | None = Field(default=None, max_length=40)
    correo: EmailStr | None = None
    nombre_contacto: str | None = Field(default=None, max_length=150)
    sedes: list[SedeActualizacion] | None = Field(default=None, min_length=1)

    @field_validator("nit")
    @classmethod
    def validar_nit(cls, valor):
        if valor == "0":
            raise ValueError("El NIT debe ser válido.")
        return valor

    @model_validator(mode="after")
    def validar_campos_enviados(self):
        if not self.model_fields_set:
            raise ValueError("Envía al menos un campo para actualizar.")
        if any(
            getattr(self, campo) is None
            for campo in self.model_fields_set
            if campo != "correo"
        ):
            raise ValueError("Los campos enviados no pueden tener valor null.")
        return self


class ClienteSalida(EsquemaBase):
    model_config = ConfigDict(from_attributes=True, extra="forbid")

    id: int
    razon_social: str
    nit: str
    telefono: str
    correo: str
    nombre_contacto: str
    sedes: list[SedeSalida]


class ErrorCampo(EsquemaBase):
    campo: str
    mensaje: str


class ErrorInfo(EsquemaBase):
    codigo: str
    mensaje: str
    detalles: list[ErrorCampo] = Field(default_factory=list)


class ErrorRespuesta(EsquemaBase):
    error: ErrorInfo


RESPUESTAS_NO_ENCONTRADO = {
    404: {"model": ErrorRespuesta, "description": "El registro no existe."}
}
RESPUESTAS_CONFLICTO = {
    409: {"model": ErrorRespuesta, "description": "La operación entra en conflicto."}
}
RESPUESTAS_VALIDACION = {
    422: {"model": ErrorRespuesta, "description": "La solicitud no es válida."}
}
RESPUESTAS_BASE_DATOS = {
    503: {"model": ErrorRespuesta, "description": "La base de datos no está disponible."}
}
