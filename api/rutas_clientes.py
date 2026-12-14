"""Endpoints CRUD de clientes y sus sedes."""

from fastapi import APIRouter, Path, Response, status

from api.esquemas import (
    RESPUESTAS_BASE_DATOS,
    RESPUESTAS_CONFLICTO,
    RESPUESTAS_NO_ENCONTRADO,
    RESPUESTAS_VALIDACION,
    ClienteActualizacion,
    ClienteEntrada,
    ClienteSalida,
)
from services import cliente_service


router = APIRouter(prefix="/clientes", tags=["Clientes"])


@router.post(
    "",
    response_model=ClienteSalida,
    status_code=status.HTTP_201_CREATED,
    summary="Crear cliente con sedes",
    responses={**RESPUESTAS_CONFLICTO, **RESPUESTAS_VALIDACION, **RESPUESTAS_BASE_DATOS},
)
def crear_cliente(datos: ClienteEntrada):
    return cliente_service.registrar_cliente(datos.model_dump(mode="json"))


@router.get(
    "",
    response_model=list[ClienteSalida],
    summary="Listar clientes",
    responses=RESPUESTAS_BASE_DATOS,
)
def listar_clientes():
    return cliente_service.listar_clientes()


@router.get(
    "/{cliente_id}",
    response_model=ClienteSalida,
    summary="Consultar cliente por ID",
    responses={**RESPUESTAS_NO_ENCONTRADO, **RESPUESTAS_VALIDACION, **RESPUESTAS_BASE_DATOS},
)
def obtener_cliente(cliente_id: int = Path(gt=0)):
    return cliente_service.obtener_cliente(cliente_id)


@router.put(
    "/{cliente_id}",
    response_model=ClienteSalida,
    summary="Reemplazar cliente y sus sedes",
    responses={**RESPUESTAS_NO_ENCONTRADO, **RESPUESTAS_CONFLICTO, **RESPUESTAS_VALIDACION, **RESPUESTAS_BASE_DATOS},
)
def reemplazar_cliente(datos: ClienteEntrada, cliente_id: int = Path(gt=0)):
    return cliente_service.actualizar_cliente(
        cliente_id, datos.model_dump(mode="json")
    )


@router.patch(
    "/{cliente_id}",
    response_model=ClienteSalida,
    summary="Actualizar parcialmente cliente",
    responses={**RESPUESTAS_NO_ENCONTRADO, **RESPUESTAS_CONFLICTO, **RESPUESTAS_VALIDACION, **RESPUESTAS_BASE_DATOS},
)
def actualizar_cliente(datos: ClienteActualizacion, cliente_id: int = Path(gt=0)):
    return cliente_service.actualizar_cliente(
        cliente_id, datos.model_dump(mode="json", exclude_unset=True)
    )


@router.delete(
    "/{cliente_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar cliente sin historial",
    responses={**RESPUESTAS_NO_ENCONTRADO, **RESPUESTAS_CONFLICTO, **RESPUESTAS_VALIDACION, **RESPUESTAS_BASE_DATOS},
)
def eliminar_cliente(cliente_id: int = Path(gt=0)):
    cliente_service.eliminar_cliente(cliente_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
