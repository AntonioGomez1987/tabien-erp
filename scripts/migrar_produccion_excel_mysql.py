"""Importa producción e inventario de apertura desde el libro de operación."""

import argparse
from collections import OrderedDict
from datetime import date, datetime, timedelta
from pathlib import Path

from openpyxl import load_workbook
from sqlalchemy import delete, func, select

from data.database import Base, abrir_sesion, obtener_engine
from models.db_models import LoteInventarioDB, ProductoDB, ProduccionDB
from services.produccion_service import generar_lote


def _fecha_excel(valor, referencia):
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    if isinstance(valor, str):
        for formato in ("%d/%m/%Y", "%Y-%m-%d"):
            try:
                return datetime.strptime(valor.strip(), formato).date()
            except ValueError:
                continue
    raise ValueError(f"Fecha no válida en {referencia}: {valor!r}.")


def _entero(valor, referencia):
    try:
        numero = int(valor)
    except (TypeError, ValueError) as error:
        raise ValueError(f"Valor entero no válido en {referencia}: {valor!r}.") from error
    if isinstance(valor, float) and not valor.is_integer():
        raise ValueError(f"Se esperaba un entero en {referencia}: {valor!r}.")
    return numero


def _texto_lote(valor):
    if valor is None:
        return ""
    if isinstance(valor, float) and valor.is_integer():
        return str(int(valor))
    return str(valor).strip()


def _cargar_filas_entrada(hoja, dias_por_codigo):
    producciones = []
    lotes_producidos = set()
    ordenes_encontradas = set()
    avisos_lotes = set()

    for fila in range(7, hoja.max_row + 1):
        orden, codigo, nombre, cantidad, precio, fecha, lote_excel, _valor = (
            hoja.cell(fila, columna).value for columna in range(2, 10)
        )
        if not isinstance(orden, (int, float)) or not codigo:
            continue
        orden = _entero(orden, f"Entradas!B{fila}")
        if orden <= 0:
            continue

        codigo = str(codigo).strip().upper()
        if codigo not in dias_por_codigo:
            raise ValueError(
                f"El código {codigo} de Entradas!C{fila} no existe en el catálogo Excel de MySQL."
            )
        cantidad = _entero(cantidad, f"Entradas!E{fila}")
        precio = _entero(precio, f"Entradas!F{fila}")
        if cantidad <= 0 or precio < 0:
            raise ValueError(f"Cantidad o precio no válido en la fila {fila} de Entradas.")

        fecha_fabricacion = _fecha_excel(fecha, f"Entradas!G{fila}")
        fecha_lote = fecha_fabricacion.strftime("%d/%m/%Y")
        lote = generar_lote(codigo, fecha_fabricacion)
        lote_excel_texto = _texto_lote(lote_excel)
        if lote_excel_texto and lote_excel_texto != lote:
            avisos_lotes.add((codigo, fecha_lote, lote_excel_texto, lote))

        producciones.append(
            ProduccionDB(
                orden=str(orden),
                codigo=codigo,
                nombre=str(nombre).strip(),
                cantidad=cantidad,
                fecha_fabricacion=fecha_fabricacion,
                lote=lote,
                fecha_vencimiento=fecha_fabricacion
                + timedelta(days=dias_por_codigo[codigo]),
                valor_lote=cantidad * precio,
            )
        )
        lotes_producidos.add((codigo, lote))
        ordenes_encontradas.add(orden)

    if not ordenes_encontradas:
        raise ValueError("No se encontraron registros de producción válidos en Entradas.")
    return producciones, lotes_producidos, avisos_lotes, min(ordenes_encontradas), max(ordenes_encontradas)


def _cargar_saldo_inventario(hoja, dias_por_codigo, lotes_producidos):
    lotes = OrderedDict()
    avisos_lotes = set()
    for fila in range(7, hoja.max_row + 1):
        codigo, lote_excel, _nombre, fecha, _vencimiento, _entradas, _salidas, saldo = (
            hoja.cell(fila, columna).value for columna in range(2, 10)
        )
        if not codigo or str(codigo).strip().upper() not in dias_por_codigo:
            continue

        codigo = str(codigo).strip().upper()
        saldo = _entero(saldo, f"Inventario!I{fila}")
        if saldo < 0:
            raise ValueError(f"El saldo del lote en Inventario!I{fila} no puede ser negativo.")

        fecha_fabricacion = _fecha_excel(fecha, f"Inventario!E{fila}")
        lote = generar_lote(codigo, fecha_fabricacion)
        lote_excel_texto = _texto_lote(lote_excel)
        if lote_excel_texto and lote_excel_texto != lote:
            if saldo > 0:
                raise ValueError(
                    f"El lote con saldo en Inventario!C{fila} no coincide con la regla "
                    f"automática: el Excel dice {lote_excel_texto} y se genera {lote}."
                )
            avisos_lotes.add(
                (codigo, fecha_fabricacion.strftime("%d/%m/%Y"), lote_excel_texto, lote)
            )
        if (codigo, lote) not in lotes_producidos:
            raise ValueError(
                f"El lote {lote} de Inventario!C{fila} no tiene una producción "
                "correspondiente en la hoja Entradas."
            )

        clave = (codigo, lote)
        if clave in lotes:
            raise ValueError(f"El Excel repite el lote {lote} para el producto {codigo}.")
        vencimiento = fecha_fabricacion + timedelta(days=dias_por_codigo[codigo])
        lotes[clave] = LoteInventarioDB(
            codigo=codigo,
            cantidad=saldo,
            lote=lote,
            fecha_fabricacion=fecha_fabricacion,
            fecha_vencimiento=vencimiento,
        )

    if not lotes:
        raise ValueError("No se encontraron lotes válidos en la hoja Inventario.")
    return list(lotes.values()), avisos_lotes


def _ultima_cuenta(hoja_salidas):
    consecutivos = []
    for (valor,) in hoja_salidas.iter_rows(min_row=7, min_col=2, max_col=2, values_only=True):
        if isinstance(valor, str) and valor.strip().upper().startswith("CDC"):
            sufijo = valor.strip().upper()[3:]
            if sufijo.isdigit():
                consecutivos.append(int(sufijo))
    if not consecutivos:
        raise ValueError("No se encontraron cuentas de cobro en la hoja Salidas.")
    return max(consecutivos)


def leer_excel(ruta_excel, productos_catalogo):
    ruta = Path(ruta_excel).expanduser()
    if not ruta.is_file():
        raise FileNotFoundError(f"No se encuentra el archivo Excel: {ruta}")

    libro = load_workbook(ruta, read_only=True, data_only=True, keep_vba=False)
    try:
        faltantes = {"Entradas", "Inventario", "Salidas"} - set(libro.sheetnames)
        if faltantes:
            raise ValueError("Faltan hojas requeridas: " + ", ".join(sorted(faltantes)) + ".")

        dias_por_codigo = {
            producto["codigo"]: producto["dias_vencimiento"]
            for producto in productos_catalogo
        }
        (
            producciones,
            lotes_producidos,
            avisos_entrada,
            primera_orden,
            ultima_orden,
        ) = _cargar_filas_entrada(
            libro["Entradas"], dias_por_codigo
        )
        lotes_inventario, avisos_inventario = _cargar_saldo_inventario(
            libro["Inventario"], dias_por_codigo, lotes_producidos
        )
        ultima_cuenta = _ultima_cuenta(libro["Salidas"])
        return (
            producciones,
            lotes_inventario,
            ultima_cuenta,
            avisos_entrada | avisos_inventario,
            primera_orden,
            ultima_orden,
        )
    finally:
        libro.close()


def importar(ruta_excel, reemplazar_existentes=False):
    engine = obtener_engine()
    Base.metadata.create_all(
        bind=engine, tables=[ProduccionDB.__table__, LoteInventarioDB.__table__]
    )

    with abrir_sesion() as sesion:
        productos = sesion.scalars(select(ProductoDB)).all()
        if not productos:
            raise RuntimeError(
                "Primero importa el catálogo oficial de productos desde el Excel."
            )
        productos_catalogo = [
            {"codigo": producto.codigo, "dias_vencimiento": producto.dias_vencimiento}
            for producto in productos
        ]

    (
        producciones,
        inventario,
        ultima_cuenta,
        avisos_lotes,
        primera_orden,
        ultima_orden,
    ) = leer_excel(
        ruta_excel,
        productos_catalogo,
    )

    with abrir_sesion() as sesion:
        filas_produccion = sesion.scalar(
            select(func.count()).select_from(ProduccionDB)
        )
        filas_inventario = sesion.scalar(
            select(func.count()).select_from(LoteInventarioDB)
        )
        if (filas_produccion or filas_inventario) and not reemplazar_existentes:
            raise RuntimeError(
                "Producción o inventario ya tiene registros. Para sustituir el lote "
                "de datos inicial, ejecuta con --reemplazar-produccion-inventario."
            )
        if reemplazar_existentes:
            sesion.execute(delete(LoteInventarioDB))
            sesion.execute(delete(ProduccionDB))
        sesion.add_all(producciones)
        sesion.add_all(inventario)

    print("Producción e inventario inicial importados desde el Excel.")
    print(f"Órdenes de producción incluidas: {primera_orden} a {ultima_orden}.")
    print(f"Registros de producción: {len(producciones)}.")
    print(f"Lotes de inventario: {len(inventario)}.")
    print(
        f"Saldo actual importado desde Inventario al cierre de CDC{ultima_cuenta:04d}: "
        f"{sum(lote.cantidad for lote in inventario)} unidades."
    )
    if avisos_lotes:
        print(f"Se regeneraron automáticamente {len(avisos_lotes)} lotes que tenían otro valor en el Excel:")
        for codigo, fecha, lote_excel, lote_generado in sorted(avisos_lotes):
            print(f"- {codigo}, {fecha}: Excel {lote_excel} → generado {lote_generado} (saldo cero).")


def main():
    parser = argparse.ArgumentParser(
        description="Carga el historial de Entradas y el saldo inicial de Inventario desde Excel."
    )
    parser.add_argument("archivo_excel", help="Ruta del libro .xlsm de operación")
    parser.add_argument(
        "--reemplazar-produccion-inventario",
        action="store_true",
        help="sustituye los registros actuales de producción e inventario en MySQL",
    )
    argumentos = parser.parse_args()
    try:
        importar(argumentos.archivo_excel, argumentos.reemplazar_produccion_inventario)
    except Exception as error:
        parser.exit(1, f"Error al importar producción e inventario: {error}\n")


if __name__ == "__main__":
    main()
