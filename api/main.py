import logging
import os

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from api.routers.clientes import router as clientes_router
from api.routers.sedes import router as sedes_router


logger = logging.getLogger(__name__)

app = FastAPI(
    title="TABien ERP API",
    description="API REST para administrar clientes y sus sedes de entrega.",
    version="1.0.0",
)

origenes_predeterminados = (
    "http://localhost:3000,http://127.0.0.1:3000,"
    "http://localhost:5173,http://127.0.0.1:5173,"
    "http://localhost:4200,http://127.0.0.1:4200"
)
origenes_permitidos = [
    origen.strip()
    for origen in os.getenv("CORS_ORIGINS", origenes_predeterminados).split(",")
    if origen.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origenes_permitidos,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type"],
)

app.include_router(clientes_router)
app.include_router(sedes_router)


@app.get("/health", tags=["Estado"], summary="Comprobar que la API está activa")
def comprobar_estado():
    return {"estado": "activo"}


@app.exception_handler(SQLAlchemyError)
async def manejar_error_base_datos(request: Request, error: SQLAlchemyError):
    logger.exception("Error al consultar o modificar MySQL", exc_info=error)
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "codigo": "error_base_datos",
                "mensaje": "No se pudo completar la operación en la base de datos.",
            }
        },
    )


@app.exception_handler(Exception)
async def manejar_error_interno(request: Request, error: Exception):
    logger.exception("Error interno de la API", exc_info=error)
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "codigo": "error_interno",
                "mensaje": "Ocurrió un error interno. Intenta de nuevo más tarde.",
            }
        },
    )
