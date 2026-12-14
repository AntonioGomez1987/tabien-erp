from models.cliente import Cliente, Sede
from repositories import (
    cuenta_cobro_repository,
    despacho_repository,
    cliente_repository,
    pendiente_repository,
)
from services.excepciones import ConflictoError, RecursoNoEncontradoError


def registrar_cliente(datos):
    """Valida el cliente y sus sedes antes de pedirle al repositorio que lo guarde."""
    nit = str(datos.get("nit") or "").strip()
    if not nit or nit == "0":
        raise ValueError("Ingrese un NIT válido para registrar un cliente nuevo.")
    if cliente_repository.buscar_por_nit(nit):
        raise ConflictoError(f"Ya existe un cliente con el NIT {nit}.")

    sedes_recibidas = datos.get("sedes", [])
    if not isinstance(sedes_recibidas, list):
        raise ValueError("Las sedes deben recibirse como una lista.")

    sedes = []
    for sede in sedes_recibidas:
        nombre_sede = str(sede.get("nombre", ""))
        direccion_sede = str(sede.get("direccion", ""))
        if not direccion_sede.strip():
            raise ValueError("La dirección de cada sede es obligatoria al registrarla.")
        sedes.append(
            Sede(
                nombre=nombre_sede,
                direccion=direccion_sede,
                telefono=str(sede.get("telefono", "")),
            )
        )

    cliente = Cliente(
        id=0,  # MySQL asigna el ID al insertar y devuelve el valor real.
        razon_social=str(datos.get("razon_social", "")),
        nit=nit,
        telefono=str(datos.get("telefono", "")),
        correo=str(datos.get("correo") or ""),
        nombre_contacto=str(datos.get("nombre_contacto", "")),
        sedes=tuple(sedes),
    )
    guardado = cliente_repository.agregar(cliente.a_diccionario())
    return Cliente.desde_diccionario(guardado)


def listar_clientes():
    return [Cliente.desde_diccionario(registro) for registro in cliente_repository.listar()]


def buscar_por_id(cliente_id):
    registro = cliente_repository.buscar_por_id(cliente_id)
    return Cliente.desde_diccionario(registro) if registro else None


def obtener_cliente(cliente_id):
    cliente = buscar_por_id(cliente_id)
    if cliente is None:
        raise RecursoNoEncontradoError("No se encontró el cliente solicitado.")
    return cliente


def buscar_por_nit(nit):
    registro = cliente_repository.buscar_por_nit(str(nit))
    return Cliente.desde_diccionario(registro) if registro else None


def actualizar_cliente(cliente_id, datos):
    """Reemplaza los datos de cliente y sus sedes en una sola transacción."""
    actual = cliente_repository.buscar_por_id(cliente_id)
    if actual is None:
        raise RecursoNoEncontradoError("No se encontró el cliente solicitado.")

    datos_actualizados = {**actual, **datos}
    nit = str(datos_actualizados.get("nit") or "").strip()
    if not nit or nit == "0":
        raise ValueError("Ingrese un NIT válido para registrar un cliente.")
    otro = cliente_repository.buscar_por_nit(nit)
    if otro and int(otro["id"]) != int(cliente_id):
        raise ConflictoError(f"Ya existe un cliente con el NIT {nit}.")

    sedes_recibidas = datos_actualizados.get("sedes", [])
    if not isinstance(sedes_recibidas, list):
        raise ValueError("Las sedes deben recibirse como una lista.")
    sedes = []
    for sede in sedes_recibidas:
        nombre = str(sede.get("nombre", ""))
        direccion = str(sede.get("direccion", ""))
        if "sedes" in datos and not direccion.strip():
            raise ValueError("La dirección de cada sede es obligatoria al registrarla.")
        sedes.append(
            Sede(
                nombre=nombre,
                direccion=direccion,
                telefono=str(sede.get("telefono", "")),
            )
        )

    cliente = Cliente(
        id=int(cliente_id),
        razon_social=str(datos_actualizados.get("razon_social", "")),
        nit=nit,
        telefono=str(datos_actualizados.get("telefono", "")),
        correo=str(datos_actualizados.get("correo") or ""),
        nombre_contacto=str(datos_actualizados.get("nombre_contacto", "")),
        sedes=tuple(sedes),
    )
    actualizado = cliente_repository.actualizar(cliente_id, cliente.a_diccionario())
    if actualizado is None:
        raise RecursoNoEncontradoError("No se encontró el cliente solicitado.")
    return Cliente.desde_diccionario(actualizado)


def eliminar_cliente(cliente_id):
    """Elimina el cliente y sus sedes solo si no se usan en datos históricos."""
    cliente = cliente_repository.buscar_por_id(cliente_id)
    if cliente is None:
        raise RecursoNoEncontradoError("No se encontró el cliente solicitado.")
    nit = str(cliente.get("nit") or "").strip().casefold()
    razon_social = str(cliente.get("razon_social", "")).strip().casefold()

    cuentas_cliente = []
    for cuenta in cuenta_cobro_repository.listar():
        datos_cliente = cuenta.get("cliente", {})
        mismo_id = (
            datos_cliente.get("id") is not None
            and str(datos_cliente["id"]) == str(cliente_id)
        )
        mismo_nit = bool(
            nit
            and str(datos_cliente.get("nit") or "").strip().casefold() == nit
        )
        mismo_nombre = bool(
            razon_social
            and str(datos_cliente.get("razon_social", "")).strip().casefold()
            == razon_social
        )
        if mismo_id or mismo_nit or mismo_nombre:
            cuentas_cliente.append(cuenta)

    cuentas_relacionadas = {
        str(cuenta.get("consecutivo", "")).strip().casefold()
        for cuenta in cuentas_cliente
    }
    nombres_historicos = {
        str(cuenta.get("cliente", {}).get("razon_social", "")).strip().casefold()
        for cuenta in cuentas_cliente
        if cuenta.get("cliente", {}).get("razon_social")
    }
    pendientes = any(
        str(pendiente.get("cliente", "")).strip().casefold()
        in nombres_historicos | {razon_social}
        or str(pendiente.get("cuenta_cobro", "")).strip().casefold()
        in cuentas_relacionadas
        for pendiente in pendiente_repository.listar()
    )
    despachos = any(
        str(despacho.get("cliente", "")).strip().casefold()
        in nombres_historicos | {razon_social}
        or str(despacho.get("cuenta_cobro", "")).strip().casefold()
        in cuentas_relacionadas
        for despacho in despacho_repository.listar()
    )
    if cuentas_cliente or pendientes or despachos:
        raise ConflictoError(
            "No se puede eliminar el cliente porque tiene cuentas de cobro, pedidos "
            "o despachos asociados."
        )
    if not cliente_repository.eliminar(cliente_id):
        raise RecursoNoEncontradoError("No se encontró el cliente solicitado.")
