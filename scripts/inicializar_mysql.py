"""Crea el esquema MySQL e importa productos, clientes y sedes desde Excel.

La opción --reemplazar-catalogos elimina únicamente las tablas de catálogo
existentes. Se exige explícitamente porque los registros actuales son pruebas.
"""

import argparse
import re
import unicodedata
from collections import OrderedDict
from pathlib import Path

from openpyxl import load_workbook
from sqlalchemy import inspect

from data.database import Base, abrir_sesion, obtener_engine
from models.db_models import ClienteDB, ProductoDB, SedeDB


TABLAS_CATALOGO = {"productos", "clientes", "sedes"}
DÍAS_VENCIMIENTO = 50


def _texto(valor):
    """Convierte valores Excel a texto sin sufijos .0 en números enteros."""
    if valor is None:
        return ""
    if isinstance(valor, float) and valor.is_integer():
        return str(int(valor)).strip()
    return str(valor).strip()


def _clave(texto):
    texto = unicodedata.normalize("NFKD", texto.casefold())
    return " ".join("".join(c for c in texto if not unicodedata.combining(c)).split())


def _leer_productos(hoja):
    productos = OrderedDict()
    for fila in hoja.iter_rows(min_row=1, min_col=2, max_col=4, values_only=True):
        codigo, nombre, precio = map(_texto, fila)
        if _clave(codigo) in {"codigo producto", "codigo"}:
            continue
        if _clave(codigo) in {"pagos", "tipo"}:
            break
        if not codigo or not nombre or not precio:
            continue
        codigo = codigo.upper()
        if not re.fullmatch(r"[A-Z]+\d+[A-Z]*", codigo):
            continue
        if codigo in productos:
            raise ValueError(f"El Excel contiene el código de producto repetido: {codigo}.")
        try:
            precio_numero = int(float(precio))
        except ValueError as error:
            raise ValueError(f"Precio no válido para el producto {codigo}: {precio}.") from error
        if precio_numero <= 0:
            raise ValueError(f"El precio del producto {codigo} debe ser mayor que cero.")
        productos[codigo] = {
            "codigo": codigo,
            "nombre": nombre,
            "precio": precio_numero,
            "dias_vencimiento": DÍAS_VENCIMIENTO,
        }
    if not productos:
        raise ValueError("No se encontraron productos completos en la hoja Productos.")
    return list(productos.values())


def _leer_clientes(hoja):
    clientes = OrderedDict()
    for fila in hoja.iter_rows(min_row=1, min_col=2, max_col=5, values_only=True):
        razon_social, nombre_sede, nit, telefono = map(_texto, fila)
        if _clave(razon_social) in {"razon social", "clientes"}:
            continue
        if not razon_social or not any((nombre_sede, nit, telefono)):
            continue

        nit = nit if nit and nit != "0" else ""
        llave = ("nit", _clave(nit)) if nit else ("nombre", _clave(razon_social))
        cliente = clientes.setdefault(
            llave,
            {"razon_social": razon_social, "nit": nit, "sedes": [], "telefonos": set()},
        )
        if _clave(cliente["razon_social"]) != _clave(razon_social):
            raise ValueError(
                f"El NIT {nit} aparece con razones sociales distintas: "
                f"{cliente['razon_social']} / {razon_social}."
            )

        sede_nombre = nombre_sede or razon_social
        sede_llave = _clave(sede_nombre)
        sedes_por_nombre = {_clave(sede["nombre"]): sede for sede in cliente["sedes"]}
        if sede_llave in sedes_por_nombre:
            sede = sedes_por_nombre[sede_llave]
            if telefono and sede["telefono"] and sede["telefono"] != telefono:
                raise ValueError(
                    f"La sede {sede_nombre} tiene teléfonos distintos en la hoja Clientes."
                )
            sede["telefono"] = sede["telefono"] or telefono
        else:
            cliente["sedes"].append(
                {"nombre": sede_nombre, "direccion": "", "telefono": telefono}
            )
        if telefono:
            cliente["telefonos"].add(telefono)

    if not clientes:
        raise ValueError("No se encontraron clientes completos en la hoja Clientes.")

    resultado = []
    for cliente in clientes.values():
        # El teléfono de cliente solo se completa si es uniforme entre sedes.
        telefono_cliente = next(iter(cliente["telefonos"])) if len(cliente["telefonos"]) == 1 else ""
        resultado.append(
            {
                "razon_social": cliente["razon_social"],
                "nit": cliente["nit"] or None,
                "telefono": telefono_cliente,
                "correo": "",
                "nombre_contacto": "",
                "sedes": cliente["sedes"],
            }
        )
    return resultado


def leer_catalogos(ruta_excel):
    ruta = Path(ruta_excel).expanduser()
    if not ruta.is_file():
        raise FileNotFoundError(f"No se encuentra el archivo Excel: {ruta}")
    libro = load_workbook(ruta, read_only=True, data_only=True, keep_vba=False)
    try:
        faltantes = {"Productos", "Clientes"} - set(libro.sheetnames)
        if faltantes:
            raise ValueError(f"Faltan hojas requeridas en el Excel: {', '.join(sorted(faltantes))}.")
        return _leer_productos(libro["Productos"]), _leer_clientes(libro["Clientes"])
    finally:
        libro.close()


def _crear_esquema(reemplazar_catalogos):
    engine = obtener_engine()
    tablas_existentes = set(inspect(engine).get_table_names())
    tablas_catalogo_existentes = tablas_existentes & TABLAS_CATALOGO
    otras_tablas = tablas_existentes - TABLAS_CATALOGO

    if reemplazar_catalogos:
        if otras_tablas:
            raise RuntimeError(
                "No se reemplazaron los catálogos porque la base contiene otras tablas: "
                + ", ".join(sorted(otras_tablas))
            )
        # Se borran solo las tres tablas de catálogo cuyos datos JSON eran de prueba.
        Base.metadata.drop_all(bind=engine, tables=[SedeDB.__table__, ClienteDB.__table__, ProductoDB.__table__])
    elif tablas_catalogo_existentes:
        raise RuntimeError(
            "Ya hay catálogos en MySQL. Para reemplazar los datos de prueba con Excel, "
            "vuelve a ejecutar el comando añadiendo --reemplazar-catalogos."
        )

    Base.metadata.create_all(bind=engine)


def importar(ruta_excel, reemplazar_catalogos=False):
    productos, clientes = leer_catalogos(ruta_excel)
    total_sedes = sum(len(cliente["sedes"]) for cliente in clientes)
    _crear_esquema(reemplazar_catalogos)

    with abrir_sesion() as sesion:
        sesion.add_all(ProductoDB(**producto) for producto in productos)
        for cliente in clientes:
            sedes = [SedeDB(**sede) for sede in cliente.pop("sedes")]
            sesion.add(ClienteDB(**cliente, sedes=sedes))

    print("Esquema de catálogos creado en MySQL.")
    print(f"Productos importados desde el Excel: {len(productos)}.")
    print(f"Clientes importados desde el Excel: {len(clientes)}.")
    print(f"Sedes importadas desde el Excel: {total_sedes}.")
    print(f"Días de vencimiento asignados según la fórmula de inventario del libro: {DÍAS_VENCIMIENTO}.")


def crear_solo_esquema():
    """Crea las tablas sin necesitar un catálogo Excel."""
    Base.metadata.create_all(bind=obtener_engine())
    print("Esquema MySQL creado. Puedes registrar productos y clientes desde el menú.")


def main():
    parser = argparse.ArgumentParser(
        description="Crea el esquema MySQL y, opcionalmente, importa catálogos desde Excel."
    )
    parser.add_argument(
        "archivo_excel",
        nargs="?",
        help="ruta del libro .xlsm con las hojas Productos y Clientes",
    )
    parser.add_argument(
        "--solo-esquema",
        action="store_true",
        help="crea las tablas sin importar datos desde Excel",
    )
    parser.add_argument(
        "--reemplazar-catalogos",
        action="store_true",
        help="elimina las tablas actuales productos, clientes y sedes antes de importar",
    )
    argumentos = parser.parse_args()
    try:
        if argumentos.solo_esquema:
            if argumentos.archivo_excel or argumentos.reemplazar_catalogos:
                parser.error("--solo-esquema no se combina con Excel ni con --reemplazar-catalogos.")
            crear_solo_esquema()
            return
        if not argumentos.archivo_excel:
            parser.error("Indica un libro Excel o usa --solo-esquema.")
        importar(argumentos.archivo_excel, argumentos.reemplazar_catalogos)
    except Exception as error:
        parser.exit(1, f"Error al importar catálogos: {error}\n")


if __name__ == "__main__":
    main()
