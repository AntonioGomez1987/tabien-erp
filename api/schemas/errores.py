from pydantic import BaseModel


class ErrorDetalle(BaseModel):
    codigo: str
    mensaje: str


class ErrorSolicitud(BaseModel):
    detail: ErrorDetalle


class ErrorInterno(BaseModel):
    error: ErrorDetalle
