from pydantic import BaseModel, ConfigDict, Field, field_validator

from api.schemas.sedes import SedeEntrada


class ClienteEntrada(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    razon_social: str = Field(min_length=1, max_length=180)
    nit: str = Field(min_length=1, max_length=40)
    telefono: str = Field(default="", max_length=40)
    correo: str = Field(default="", max_length=180)
    nombre_contacto: str = Field(default="", max_length=150)

    @field_validator("razon_social", "nit")
    @classmethod
    def no_aceptar_solo_espacios(cls, valor):
        if not valor.strip():
            raise ValueError("El campo no puede estar vacío.")
        return valor


class ClienteCrear(ClienteEntrada):
    sedes: list[SedeEntrada] = Field(min_length=1)


class SedeRespuesta(BaseModel):
    id: int
    cliente_id: int
    nombre: str
    direccion: str
    telefono: str


class ClienteRespuesta(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    id: int
    razon_social: str
    nit: str | None
    telefono: str
    correo: str
    nombre_contacto: str
    sedes: list[SedeRespuesta] = Field(default_factory=list)
