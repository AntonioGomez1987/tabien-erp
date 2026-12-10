from fastapi import APIRouter, HTTPException, Path, Response, status

from api.schemas.sedes import SedeEntrada, SedeRespuesta
from api.schemas.errores import ErrorInterno, ErrorSolicitud
from services import sede_service


router = APIRouter(prefix="/api/sedes", tags=["Sedes"])

ERROR_400 = {
    "model": ErrorSolicitud,
    "description": "Los datos enviados no cumplen las reglas del negocio.",
}
ERROR_404 = {
    "model": ErrorSolicitud,
    "description": "No existe la sede solicitada.",
}
ERROR_500 = {
    "model": ErrorInterno,
    "description": "Error interno de persistencia o del servidor.",
}


def _no_encontrada():
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail={"codigo": "sede_no_encontrada", "mensaje": "No existe esa sede."},
    )


@router.get(
    "/{sede_id}",
    response_model=SedeRespuesta,
    summary="Consultar sede por ID",
    responses={404: ERROR_404, 500: ERROR_500},
)
def consultar_sede(sede_id: int = Path(gt=0)):
    sede = sede_service.buscar_sede(sede_id)
    if sede is None:
        raise _no_encontrada()
    return sede


@router.put(
    "/{sede_id}",
    response_model=SedeRespuesta,
    summary="Reemplazar datos de una sede",
    responses={400: ERROR_400, 404: ERROR_404, 500: ERROR_500},
)
def reemplazar_sede(datos: SedeEntrada, sede_id: int = Path(gt=0)):
    try:
        sede = sede_service.actualizar_sede(sede_id, datos.model_dump())
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"codigo": "datos_invalidos", "mensaje": str(error)},
        ) from error
    if sede is None:
        raise _no_encontrada()
    return sede


@router.delete(
    "/{sede_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar sede",
    responses={404: ERROR_404, 500: ERROR_500},
)
def eliminar_sede(sede_id: int = Path(gt=0)):
    if not sede_service.eliminar_sede(sede_id):
        raise _no_encontrada()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
