"""Aplicación FastAPI; puede ejecutarse sin arrancar el menú de consola."""

import os

from dotenv import load_dotenv
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, OperationalError

from api.rutas_clientes import router as clientes_router
from api.rutas_inventario import router as inventario_router
from api.rutas_productos import router as productos_router
from api.rutas_producciones import router as producciones_router
from services.excepciones import ConflictoError, RecursoNoEncontradoError


load_dotenv()

_origenes_env = os.getenv(
    "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
)
_origenes_cors = [
    origen.strip() for origen in _origenes_env.split(",") if origen.strip()
]

app = FastAPI(
    title="TABien ERP API",
    description="API REST para administrar productos y clientes del ERP.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origenes_cors,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(productos_router, prefix="/api/v1")
app.include_router(clientes_router, prefix="/api/v1")
app.include_router(producciones_router, prefix="/api/v1")
app.include_router(inventario_router, prefix="/api/v1")

@app.get("/health", tags=["Sistema"], summary="Verificar estado del servicio")
def health():
    return {"status": "ok"}


def _respuesta_error(codigo, mensaje, status_code, detalles=None):
    """Construye el formato de error estable que consumirá cualquier frontend."""
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "codigo": codigo,
                "mensaje": mensaje,
                "detalles": detalles or [],
            }
        },
    )


@app.exception_handler(RecursoNoEncontradoError)
async def recurso_no_encontrado(_request: Request, error: RecursoNoEncontradoError):
    return _respuesta_error(
        "not_found", str(error), status.HTTP_404_NOT_FOUND
    )


@app.exception_handler(ConflictoError)
async def conflicto(_request: Request, error: ConflictoError):
    return _respuesta_error(
        "conflict", str(error), status.HTTP_409_CONFLICT
    )


@app.exception_handler(ValueError)
async def datos_no_validos(_request: Request, error: ValueError):
    return _respuesta_error(
        "validation_error", str(error), status.HTTP_422_UNPROCESSABLE_ENTITY
    )


@app.exception_handler(RequestValidationError)
async def solicitud_no_valida(_request: Request, error: RequestValidationError):
    detalles = []
    for item in error.errors():
        ubicacion = list(item.get("loc", ()))
        if ubicacion and ubicacion[0] in {"body", "path", "query"}:
            ubicacion.pop(0)
        detalles.append(
            {
                "campo": ".".join(str(parte) for parte in ubicacion),
                "mensaje": item.get("msg", "Valor no válido."),
            }
        )
    return _respuesta_error(
        "validation_error",
        "La solicitud contiene datos no válidos.",
        status.HTTP_422_UNPROCESSABLE_ENTITY,
        detalles,
    )


@app.exception_handler(IntegrityError)
async def conflicto_de_base_datos(_request: Request, _error: IntegrityError):
    return _respuesta_error(
        "conflict",
        "El registro entra en conflicto con datos existentes.",
        status.HTTP_409_CONFLICT,
    )


@app.exception_handler(OperationalError)
async def base_de_datos_no_disponible(_request: Request, _error: OperationalError):
    return _respuesta_error(
        "database_unavailable",
        "No fue posible acceder a la base de datos.",
        status.HTTP_503_SERVICE_UNAVAILABLE,
    )
