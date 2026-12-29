"""Consulta de saldos de inventario por lote."""

from fastapi import APIRouter

from api.esquemas import InventarioLoteSalida, RESPUESTAS_BASE_DATOS
from services import inventario_service


router = APIRouter(prefix="/inventario", tags=["Inventario"])


@router.get(
    "/lotes",
    response_model=list[InventarioLoteSalida],
    summary="Listar saldos actuales de inventario por lote",
    responses=RESPUESTAS_BASE_DATOS,
)
def listar_lotes_inventario():
    return [lote.a_diccionario() for lote in inventario_service.listar_lotes()]
