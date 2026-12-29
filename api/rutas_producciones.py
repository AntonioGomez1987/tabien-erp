"""Consulta y edición controlada de registros de producción."""

from fastapi import APIRouter, Path

from api.esquemas import (
    RESPUESTAS_BASE_DATOS,
    RESPUESTAS_CONFLICTO,
    RESPUESTAS_NO_ENCONTRADO,
    RESPUESTAS_VALIDACION,
    ProduccionActualizacion,
    ProduccionSalida,
)
from services import produccion_service


router = APIRouter(prefix="/producciones", tags=["Producciones"])


@router.get(
    "",
    response_model=list[ProduccionSalida],
    summary="Listar producciones individuales",
    responses=RESPUESTAS_BASE_DATOS,
)
def listar_producciones():
    return produccion_service.listar_producciones()


@router.get(
    "/{produccion_id}",
    response_model=ProduccionSalida,
    summary="Consultar producción por ID",
    responses={**RESPUESTAS_NO_ENCONTRADO, **RESPUESTAS_BASE_DATOS},
)
def obtener_produccion(produccion_id: int = Path(gt=0)):
    return produccion_service.obtener_produccion(produccion_id)


@router.put(
    "/{produccion_id}",
    response_model=ProduccionSalida,
    summary="Editar producción y ajustar inventario",
    description=(
        "Actualiza orden, cantidad y fecha de fabricación. Ajusta el lote de inventario "
        "en la misma transacción. Solo permite la edición si el lote no tiene reservas "
        "ni despachos y su saldo coincide con la producción registrada."
    ),
    responses={
        **RESPUESTAS_NO_ENCONTRADO,
        **RESPUESTAS_CONFLICTO,
        **RESPUESTAS_VALIDACION,
        **RESPUESTAS_BASE_DATOS,
    },
)
def editar_produccion(datos: ProduccionActualizacion, produccion_id: int = Path(gt=0)):
    return produccion_service.editar_produccion(
        produccion_id, datos.model_dump()
    )
