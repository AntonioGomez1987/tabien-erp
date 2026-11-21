from datetime import date

from utils.fechas import normalizar_fecha


def mostrar_pendientes(pendientes):
    if not pendientes:
        print("No hay pendientes registrados.\n")
        return

    print("\n===== PEDIDOS PENDIENTES =====\n")
    for pendiente in pendientes:
        print(f"Cuenta: {pendiente.cuenta_cobro}")
        print(f"Producto: {pendiente.nombre}")
        print(f"Pendiente por producir: {pendiente.cantidad_pendiente}")
        print(f"Listo para entregar: {pendiente.cantidad_lista_para_entregar}")
        for lote in pendiente.lotes_listos:
            print(
                f"  Lote {lote.lote}: {lote.cantidad} unidades "
                f"(fabricado {lote.fecha_fabricacion}, vence {lote.fecha_vencimiento})"
            )
        print(f"Estado: {pendiente.estado}")
        print(f"Cliente: {pendiente.cliente}")
        print(f"Fecha: {pendiente.fecha}")
        print("------------------------")


def mostrar_pendiente_registrado(cantidad):
    print(f"\nQuedaron {cantidad} unidades pendientes.")
    print("El pedido fue registrado en pendientes.")


def mostrar_lotes_listos(lotes_listos):
    print("\n===== LOTES LISTOS PARA ENTREGAR =====\n")
    for indice, asignacion in enumerate(lotes_listos, start=1):
        print(
            f"{indice}. Cuenta {asignacion['cuenta_cobro']} | "
            f"{asignacion['cliente']} | {asignacion['nombre']} "
            f"({asignacion['codigo']}) | Lote {asignacion['lote']} | "
            f"Listas: {asignacion['cantidad']}"
        )
    print("0. Volver")


def solicitar_seleccion_entrega(total):
    return input(f"Seleccione el lote a entregar (1-{total}, 0 para volver): ").strip()


def solicitar_cantidad_entrega():
    return input("Cantidad a entregar: ").strip()


def solicitar_fecha_entrega(fecha_hoy=None):
    fecha_hoy = fecha_hoy or date.today().strftime("%d/%m/%Y")
    while True:
        fecha = input(f"Fecha de entrega (DD/MM/AAAA, Enter para {fecha_hoy}): ").strip()
        try:
            return normalizar_fecha(fecha or fecha_hoy, "La fecha de entrega")
        except ValueError as error:
            print(error)


def mostrar_entrega_confirmada(asignacion, cantidad, fecha):
    print(
        f"Se entregaron {cantidad} unidades de {asignacion['nombre']} "
        f"(lote {asignacion['lote']}) a {asignacion['cliente']} el {fecha}."
    )


def preguntar_otra_entrega():
    while True:
        respuesta = input("¿Desea registrar otra entrega? (S/N): ").strip().upper()
        if respuesta in ("S", "N"):
            return respuesta == "S"
        print("Ingrese S para registrar otra entrega o N para volver al menú.")


def mostrar_sin_pedidos_listos():
    print("No hay pedidos listos para entregar.\n")


def mostrar_error_entrega(mensaje):
    print(f"No se pudo registrar la entrega: {mensaje}\n")
