from models.cuenta_cobro import CuentaCobro, DetalleCuentaCobro
from repositories import cuenta_cobro_repository
from services import (
    cliente_service,
    inventario_service,
    pendiente_service,
    producto_service,
)
from utils.fechas import normalizar_fecha


FORMAS_PAGO = ("Nequi", "Daviplata", "Efectivo")


def preparar_cuenta_cobro(datos):
    """Valida los datos y construye una cuenta sin guardarla todavía."""
    fecha = normalizar_fecha(datos.get("fecha", ""), "La fecha de la cuenta")

    cliente_id = _convertir_entero(datos.get("cliente_id"), "ID del cliente")
    cliente = cliente_service.buscar_por_id(cliente_id)
    if cliente is None:
        raise ValueError("No se encontró el cliente seleccionado.")

    indice_sede = _convertir_entero(datos.get("sede"), "Número de sede") - 1
    if not 0 <= indice_sede < len(cliente.sedes):
        raise ValueError("Seleccione una sede válida del cliente.")
    sede = cliente.sedes[indice_sede]

    lineas = datos.get("productos", [])
    if not lineas:
        raise ValueError("La cuenta debe incluir al menos un producto.")

    detalles = []
    for linea in lineas:
        producto_id = _convertir_entero(linea.get("producto_id"), "ID del producto")
        cantidad = _convertir_entero(linea.get("cantidad"), "Cantidad")
        producto = producto_service.buscar_por_id(producto_id)
        if producto is None:
            raise ValueError(f"No se encontró el producto con ID {producto_id}.")
        if cantidad <= 0:
            raise ValueError("La cantidad de cada producto debe ser mayor que cero.")
        detalle = DetalleCuentaCobro(
            codigo=producto.codigo,
            nombre=producto.nombre,
            cantidad=cantidad,
            precio=producto.precio,
            subtotal=cantidad * producto.precio,
        )
        detalles.append(detalle)

    valor_domicilio = _convertir_entero(
        datos.get("valor_domicilio", 0), "Valor del domicilio"
    )
    forma_pago = str(datos.get("forma_pago", "")).strip()
    if forma_pago not in FORMAS_PAGO:
        raise ValueError("Seleccione una forma de pago válida.")

    subtotal = sum(detalle.subtotal for detalle in detalles)
    cuenta = CuentaCobro(
        consecutivo=cuenta_cobro_repository.siguiente_consecutivo(),
        fecha=fecha,
        cliente=cliente.a_diccionario(),
        sede={"nombre": sede.nombre, "direccion": sede.direccion},
        productos=tuple(detalles),
        forma_pago=forma_pago,
        valor_domicilio=valor_domicilio,
        total=subtotal + valor_domicilio,
    )

    return cuenta


def registrar_cuenta_cobro(cuenta):
    """Persiste la cuenta confirmada y procesa su inventario."""
    if not isinstance(cuenta, CuentaCobro):
        raise ValueError("Primero debe preparar una cuenta de cobro válida.")
    cuenta_diccionario = cuenta.a_diccionario()
    cuenta_cobro_repository.agregar(cuenta_diccionario)

    resultados = []
    for detalle in cuenta.productos:
        producto = detalle.a_diccionario()
        cantidad_pendiente = inventario_service.descontar_inventario(
            cuenta_diccionario, producto
        )
        cantidad_entregada = producto["cantidad"] - cantidad_pendiente
        if cantidad_pendiente > 0:
            pendiente_service.registrar_pendiente(
                cuenta_diccionario, producto, cantidad_pendiente
            )
        resultados.append(
            {
                "producto": producto["nombre"],
                "solicitadas": producto["cantidad"],
                "entregadas": cantidad_entregada,
                "pendientes": cantidad_pendiente,
            }
        )

    return resultados


def listar_cuentas_cobro():
    return [
        CuentaCobro.desde_diccionario(registro)
        for registro in cuenta_cobro_repository.listar()
    ]


def _convertir_entero(valor, nombre_campo):
    try:
        return int(valor)
    except (TypeError, ValueError) as error:
        raise ValueError(f"{nombre_campo} debe ser un número entero.") from error
