from models.producto import Producto
from repositories import (
    cuenta_cobro_repository,
    despacho_repository,
    pendiente_repository,
    producto_repository,
)
from services.excepciones import ConflictoError, RecursoNoEncontradoError


def registrar_producto(datos):
    """Valida las reglas del catálogo y persiste un nuevo producto."""
    codigo = str(datos.get("codigo", "")).strip().upper()
    nombre = str(datos.get("nombre", "")).strip()

    try:
        precio = int(datos.get("precio", ""))
        dias_vencimiento = int(datos.get("dias_vencimiento", ""))
    except (TypeError, ValueError) as error:
        raise ValueError("Precio y días de vencimiento deben ser números enteros.") from error

    if producto_repository.buscar_por_codigo(codigo):
        raise ConflictoError(f"Ya existe un producto con el código {codigo}.")

    producto = Producto(
        id=0,  # MySQL asigna el ID al insertar y devuelve el valor real.
        codigo=codigo,
        nombre=nombre,
        precio=precio,
        dias_vencimiento=dias_vencimiento,
    )
    guardado = producto_repository.agregar(producto.a_diccionario())
    return Producto.desde_diccionario(guardado)


def listar_productos():
    return [Producto.desde_diccionario(registro) for registro in producto_repository.listar()]


def buscar_por_codigo(codigo):
    registro = producto_repository.buscar_por_codigo(str(codigo).strip().upper())
    return Producto.desde_diccionario(registro) if registro else None


def buscar_por_id(producto_id):
    registro = producto_repository.buscar_por_id(producto_id)
    return Producto.desde_diccionario(registro) if registro else None


def obtener_producto(producto_id):
    producto = buscar_por_id(producto_id)
    if producto is None:
        raise RecursoNoEncontradoError("No se encontró el producto solicitado.")
    return producto


def actualizar_producto(producto_id, datos):
    """Actualiza un producto completo después de validar dominio y unicidad."""
    actual = producto_repository.buscar_por_id(producto_id)
    if actual is None:
        raise RecursoNoEncontradoError("No se encontró el producto solicitado.")

    datos_actualizados = {**actual, **datos}
    codigo = str(datos_actualizados.get("codigo", "")).strip().upper()
    codigo_actual = str(actual["codigo"]).strip().upper()
    if codigo != codigo_actual and _tiene_referencias_historicas(codigo_actual):
        raise ConflictoError(
            "No se puede cambiar el código porque el producto tiene movimientos "
            "o referencias históricas asociadas."
        )
    otro = producto_repository.buscar_por_codigo(codigo)
    if otro and int(otro["id"]) != int(producto_id):
        raise ConflictoError(f"Ya existe un producto con el código {codigo}.")

    producto = Producto.desde_diccionario({**datos_actualizados, "codigo": codigo})
    actualizado = producto_repository.actualizar(
        producto_id, producto.a_diccionario()
    )
    if actualizado is None:
        raise RecursoNoEncontradoError("No se encontró el producto solicitado.")
    return Producto.desde_diccionario(actualizado)


def eliminar_producto(producto_id):
    """Elimina solo productos sin movimientos ni referencias históricas JSON."""
    producto = producto_repository.buscar_por_id(producto_id)
    if producto is None:
        raise RecursoNoEncontradoError("No se encontró el producto solicitado.")
    codigo = producto["codigo"].strip().upper()

    if _tiene_referencias_historicas(codigo):
        raise ConflictoError(
            "No se puede eliminar el producto porque tiene movimientos de producción, "
            "inventario, cuentas de cobro, pedidos o despachos asociados."
        )
    if not producto_repository.eliminar(producto_id):
        raise RecursoNoEncontradoError("No se encontró el producto solicitado.")


def _tiene_referencias_historicas(codigo):
    codigo = str(codigo).strip().upper()
    tiene_cuentas = any(
        str(linea.get("codigo", "")).strip().upper() == codigo
        for cuenta in cuenta_cobro_repository.listar()
        for linea in cuenta.get("productos", [])
    )
    tiene_pendientes = any(
        str(pendiente.get("codigo", "")).strip().upper() == codigo
        for pendiente in pendiente_repository.listar()
    )
    tiene_despachos = any(
        str(despacho.get("codigo", "")).strip().upper() == codigo
        for despacho in despacho_repository.listar()
    )
    return producto_repository.tiene_historial(codigo) or any(
        (tiene_cuentas, tiene_pendientes, tiene_despachos)
    )
