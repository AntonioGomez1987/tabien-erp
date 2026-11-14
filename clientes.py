from repositories import cliente_repository

def registrar_cliente():

    print("\n===== REGISTRO DE CLIENTE =====\n")

    razon_social = input("Nombre o razon social: ")
    nit = input("Nit: ")
    telefono = input("Telefono: ")
    correo = input("Correo: ")
    nombre_contacto = input("Nombre de contacto: ")
    sedes = []

    while True:

        nombre = input("Nombre de la sede: ")
        direccion = input("Dirección: ")

        nueva_sede = {"nombre": nombre, "direccion":direccion}
        sedes.append(nueva_sede)

        respuesta = input("\n¿Desea agregar otra sede? (S/N): ").strip().upper()

        if respuesta == 'N':
            break

        elif respuesta != "S":
            print("Respuesta invalida.")

    cliente = {
        "id": cliente_repository.siguiente_id(),
        "razon_social": razon_social,
        "nit": nit,
        "telefono": telefono,
        "correo": correo,
        "nombre_contacto": nombre_contacto,
        "sedes": sedes
    }

    cliente_repository.agregar(cliente)
    print("\nCliente registrado correctamente.\n")

def buscar_cliente_por_nit():
    pass

def mostrar_clientes():

    if not cliente_repository.listar():
        print("No hay registro de clientes.")
        return

    print("\n===== CLIENTES =====\n")

    for cliente in cliente_repository.listar():
        print("ID: ", cliente["id"])
        print("Razón social: ", cliente["razon_social"])
        print("NIT: ", cliente["nit"])
        print("Teléfono: ", cliente["telefono"])
        print("Correo: ", cliente["correo"])
        print("Contacto: ", cliente["nombre_contacto"])

        print("\nSEDES")

        for sede in cliente["sedes"]:
            print(" -", sede["nombre"])
            print("   Dirección:", sede["direccion"])

        print("----------------------------")

def buscar_cliente_por_id(id):

    return cliente_repository.buscar_por_id(id)
