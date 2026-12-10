from pydantic import BaseModel, ConfigDict, Field, field_validator


class SedeEntrada(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nombre: str = Field(min_length=1, max_length=150)
    direccion: str = Field(min_length=1, max_length=240)
    telefono: str = Field(default="", max_length=40)

    @field_validator("nombre", "direccion")
    @classmethod
    def no_aceptar_solo_espacios(cls, valor):
        if not valor.strip():
            raise ValueError("El campo no puede estar vacío.")
        return valor


class SedeRespuesta(BaseModel):
    id: int
    cliente_id: int
    nombre: str
    direccion: str
    telefono: str
