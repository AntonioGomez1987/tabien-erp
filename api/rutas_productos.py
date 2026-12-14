"""Endpoints CRUD del catálogo de productos."""

from fastapi import APIRouter, Path, Response, status

from api.esquemas import (
    RESPUESTAS_BASE_DATOS,
    RESPUESTAS_CONFLICTO,
    RESPUESTAS_NO_ENCONTRADO,
    RESPUESTAS_VALIDACION,
    ProductoActualizacion,
    ProductoEntrada,
    ProductoSalida,
)
from services import producto_service


router = APIRouter(prefix="/productos", tags=["Productos"])


@router.post(
    "",
    response_model=ProductoSalida,
    status_code=status.HTTP_201_CREATED,
    summary="Crear producto",
    responses={**RESPUESTAS_CONFLICTO, **RESPUESTAS_VALIDACION, **RESPUESTAS_BASE_DATOS},
)
def crear_producto(datos: ProductoEntrada):
    return producto_service.registrar_producto(datos.model_dump())


@router.get(
    "",
    response_model=list[ProductoSalida],
    summary="Listar productos",
    responses=RESPUESTAS_BASE_DATOS,
)
def listar_productos():
    return producto_service.listar_productos()


@router.get(
    "/{producto_id}",
    response_model=ProductoSalida,
    summary="Consultar producto por ID",
    responses={**RESPUESTAS_NO_ENCONTRADO, **RESPUESTAS_VALIDACION, **RESPUESTAS_BASE_DATOS},
)
def obtener_producto(producto_id: int = Path(gt=0)):
    return producto_service.obtener_producto(producto_id)


@router.put(
    "/{producto_id}",
    response_model=ProductoSalida,
    summary="Reemplazar producto",
    responses={**RESPUESTAS_NO_ENCONTRADO, **RESPUESTAS_CONFLICTO, **RESPUESTAS_VALIDACION, **RESPUESTAS_BASE_DATOS},
)
def reemplazar_producto(datos: ProductoEntrada, producto_id: int = Path(gt=0)):
    return producto_service.actualizar_producto(producto_id, datos.model_dump())


@router.patch(
    "/{producto_id}",
    response_model=ProductoSalida,
    summary="Actualizar parcialmente producto",
    responses={**RESPUESTAS_NO_ENCONTRADO, **RESPUESTAS_CONFLICTO, **RESPUESTAS_VALIDACION, **RESPUESTAS_BASE_DATOS},
)
def actualizar_producto(datos: ProductoActualizacion, producto_id: int = Path(gt=0)):
    return producto_service.actualizar_producto(
        producto_id, datos.model_dump(exclude_unset=True)
    )


@router.delete(
    "/{producto_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar producto sin historial",
    responses={**RESPUESTAS_NO_ENCONTRADO, **RESPUESTAS_CONFLICTO, **RESPUESTAS_VALIDACION, **RESPUESTAS_BASE_DATOS},
)
def eliminar_producto(producto_id: int = Path(gt=0)):
    producto_service.eliminar_producto(producto_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
