def mostrar_despachos(despachos):
    if not despachos:
        print("No hay despachos registrados.\n")
        return

    print("\n===== DESPACHOS =====\n")
    for despacho in despachos:
        print(f"Cuenta: {despacho.cuenta_cobro} | Fecha: {despacho.fecha}")
        print(f"Cliente: {despacho.cliente}")
        print(f"Producto: {despacho.nombre} ({despacho.codigo})")
        print(f"Lote: {despacho.lote} | Cantidad: {despacho.cantidad_despachada}")
        print(
            f"Fabricación: {despacho.fecha_fabricacion} | "
            f"Vencimiento: {despacho.fecha_vencimiento}"
        )
        print("------------------------")


def solicitar_numero_cuenta():
    return input("Número de cuenta de cobro: ").strip()


def mostrar_despachos_encontrados(despachos):
    print(f"\nSe encontraron {len(despachos)} despacho(s) para la cuenta.")
    for indice, despacho in enumerate(despachos, start=1):
        print(
            f"{indice}. {despacho.nombre} | Lote {despacho.lote} | "
            f"{despacho.cantidad_despachada} unidades"
        )
    print("0. Volver")


def solicitar_despacho_para_etiqueta(total):
    return input(
        f"Seleccione un despacho para ver su etiqueta (1-{total}, 0 para volver): "
    ).strip()


def mostrar_etiqueta(despacho):
    print("\n==========")
    print("- ETIQUETA -")
    print("==========")
    print("Cuenta:", despacho.cuenta_cobro)
    print("Cliente:", despacho.cliente)
    print("Producto:", despacho.nombre)
    print("Lote:", despacho.lote)
    print("Fabricación:", despacho.fecha_fabricacion)
    print("Vencimiento:", despacho.fecha_vencimiento)
    print("Cantidad:", despacho.cantidad_despachada)


def mostrar_cuenta_sin_despachos(numero_cuenta):
    print(f"No se encontraron despachos para la cuenta {numero_cuenta}.\n")


def mostrar_error(mensaje):
    print(f"No se pudo completar la consulta: {mensaje}\n")
