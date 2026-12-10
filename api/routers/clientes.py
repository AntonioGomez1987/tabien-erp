from fastapi import APIRouter, HTTPException, Path, Response, status

from api.schemas.clientes import ClienteCrear, ClienteEntrada, ClienteRespuesta
from api.schemas.errores import ErrorInterno, ErrorSolicitud
from api.schemas.sedes import SedeEntrada, SedeRespuesta
from services import cliente_service, sede_service


router = APIRouter(prefix="/api/clientes", tags=["Clientes"])

ERROR_400 = {
    "model": ErrorSolicitud,
    "description": "Los datos enviados son inválidos para las reglas del negocio.",
}
ERROR_404_CLIENTE = {
    "model": ErrorSolicitud,
    "description": "No existe el cliente solicitado.",
}
ERROR_409_NIT = {
    "model": ErrorSolicitud,
    "description": "El NIT ya está registrado para otro cliente.",
}
ERROR_404_SEDE = {
    "model": ErrorSolicitud,
    "description": "No existe el cliente o la sede solicitada.",
}
ERROR_500 = {
    "model": ErrorInterno,
    "description": "Error interno de persistencia o del servidor.",
}


def _error_datos(mensaje):
    return {"codigo": "datos_invalidos", "mensaje": mensaje}


@router.get(
    "",
    response_model=list[ClienteRespuesta],
    summary="Listar clientes",
    responses={500: ERROR_500},
)
def listar_clientes():
    return cliente_service.listar_clientes_api()


@router.post(
    "",
    response_model=ClienteRespuesta,
    status_code=status.HTTP_201_CREATED,
    summary="Crear cliente",
    responses={400: ERROR_400, 409: ERROR_409_NIT, 500: ERROR_500},
)
def crear_cliente(datos: ClienteCrear):
    try:
        return cliente_service.crear_cliente_api(datos.model_dump())
    except cliente_service.ClienteDuplicadoError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"codigo": "nit_duplicado", "mensaje": str(error)},
        ) from error
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=_error_datos(str(error)),
        ) from error


@router.get(
    "/{cliente_id}",
    response_model=ClienteRespuesta,
    summary="Consultar cliente por ID",
    responses={404: ERROR_404_CLIENTE, 500: ERROR_500},
)
def consultar_cliente(cliente_id: int = Path(gt=0)):
    cliente = cliente_service.buscar_cliente_api(cliente_id)
    if cliente is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"codigo": "cliente_no_encontrado", "mensaje": "No existe ese cliente."},
        )
    return cliente


@router.put(
    "/{cliente_id}",
    response_model=ClienteRespuesta,
    summary="Reemplazar datos de un cliente",
    responses={
        400: ERROR_400,
        404: ERROR_404_CLIENTE,
        409: ERROR_409_NIT,
        500: ERROR_500,
    },
)
def reemplazar_cliente(datos: ClienteEntrada, cliente_id: int = Path(gt=0)):
    try:
        cliente = cliente_service.actualizar_cliente_api(
            cliente_id, datos.model_dump()
        )
    except cliente_service.ClienteDuplicadoError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"codigo": "nit_duplicado", "mensaje": str(error)},
        ) from error
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=_error_datos(str(error)),
        ) from error
    if cliente is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"codigo": "cliente_no_encontrado", "mensaje": "No existe ese cliente."},
        )
    return cliente


@router.delete(
    "/{cliente_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar cliente y sus sedes",
    responses={404: ERROR_404_CLIENTE, 500: ERROR_500},
)
def eliminar_cliente(cliente_id: int = Path(gt=0)):
    if not cliente_service.eliminar_cliente_api(cliente_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"codigo": "cliente_no_encontrado", "mensaje": "No existe ese cliente."},
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/{cliente_id}/sedes",
    response_model=list[SedeRespuesta],
    summary="Listar sedes de un cliente",
    responses={404: ERROR_404_CLIENTE, 500: ERROR_500},
)
def listar_sedes(cliente_id: int = Path(gt=0)):
    sedes = sede_service.listar_sedes_de_cliente(cliente_id)
    if sedes is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"codigo": "cliente_no_encontrado", "mensaje": "No existe ese cliente."},
        )
    return sedes


@router.post(
    "/{cliente_id}/sedes",
    response_model=SedeRespuesta,
    status_code=status.HTTP_201_CREATED,
    summary="Crear sede para un cliente",
    responses={400: ERROR_400, 404: ERROR_404_CLIENTE, 500: ERROR_500},
)
def crear_sede(datos: SedeEntrada, cliente_id: int = Path(gt=0)):
    try:
        sede = sede_service.crear_sede(cliente_id, datos.model_dump())
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=_error_datos(str(error)),
        ) from error
    if sede is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"codigo": "cliente_no_encontrado", "mensaje": "No existe ese cliente."},
        )
    return sede
