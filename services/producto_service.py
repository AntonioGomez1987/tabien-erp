from models.producto import Producto
from repositories import producto_repository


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
        raise ValueError(f"Ya existe un producto con el código {codigo}.")

    producto = Producto(
        id=producto_repository.siguiente_id(),
        codigo=codigo,
        nombre=nombre,
        precio=precio,
        dias_vencimiento=dias_vencimiento,
    )
    producto_repository.agregar(producto.a_diccionario())
    return producto


def listar_productos():
    return [Producto.desde_diccionario(registro) for registro in producto_repository.listar()]


def buscar_por_codigo(codigo):
    registro = producto_repository.buscar_por_codigo(str(codigo).strip().upper())
    return Producto.desde_diccionario(registro) if registro else None


def buscar_por_id(producto_id):
    registro = producto_repository.buscar_por_id(producto_id)
    return Producto.desde_diccionario(registro) if registro else None
