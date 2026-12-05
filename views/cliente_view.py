def solicitar_datos_cliente():
    print("\n===== REGISTRO DE CLIENTE =====\n")
    datos = {
        "razon_social": input("Nombre o razón social: "),
        "nit": input("NIT: "),
        "telefono": input("Teléfono: "),
        "correo": input("Correo: "),
        "nombre_contacto": input("Nombre de contacto: "),
        "sedes": [],
    }

    while True:
        datos["sedes"].append({
            "nombre": input("Nombre de la sede: "),
            "direccion": input("Dirección de la sede: "),
        })

        while True:
            respuesta = input("¿Desea agregar otra sede? (S/N): ").strip().upper()
            if respuesta in ("S", "N"):
                break
            print("Ingrese S para agregar una sede o N para continuar.")

        if respuesta == "N":
            return datos


def mostrar_clientes(clientes):
    if not clientes:
        print("No hay clientes registrados.\n")
        return

    print("\n===== CLIENTES =====\n")
    for cliente in clientes:
        print(f"ID: {cliente.id}")
        print(f"Razón social: {cliente.razon_social}")
        print(f"NIT: {cliente.nit}")
        print(f"Teléfono: {cliente.telefono}")
        print(f"Correo: {cliente.correo}")
        print(f"Contacto: {cliente.nombre_contacto}")
        print("Sedes:")
        for sede in cliente.sedes:
            print(f" - {sede.nombre}")
            print(f"   Dirección: {sede.direccion or 'Sin registrar en el Excel'}")
            if sede.telefono:
                print(f"   Teléfono de la sede: {sede.telefono}")
        print("----------------------------")


def mostrar_cliente_registrado(cliente):
    print(f"\nCliente {cliente.razon_social} registrado correctamente.\n")


def mostrar_error(mensaje):
    print(f"\nNo se pudo registrar el cliente: {mensaje}\n")
