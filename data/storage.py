"""Persistencia local del ERP en un archivo JSON."""

import json
import os
from pathlib import Path


ARCHIVO_DATOS = Path(__file__).with_name("tabien.json")


def cargar_datos(datos_iniciales):
    """Carga los datos guardados o devuelve los datos iniciales del sistema."""
    if not ARCHIVO_DATOS.exists():
        return datos_iniciales

    try:
        with ARCHIVO_DATOS.open("r", encoding="utf-8") as archivo:
            datos = json.load(archivo)
    except (OSError, json.JSONDecodeError) as error:
        raise RuntimeError(
            f"No se pudieron leer los datos de {ARCHIVO_DATOS}: {error}"
        ) from error

    if not isinstance(datos, dict):
        raise RuntimeError(f"El archivo {ARCHIVO_DATOS} no contiene un objeto JSON válido.")

    for nombre, valor_inicial in datos_iniciales.items():
        if nombre not in datos or not isinstance(datos[nombre], list):
            datos[nombre] = valor_inicial

    return datos


def guardar_datos(datos):
    """Guarda una copia completa de los datos y reemplaza el archivo de forma segura."""
    ARCHIVO_DATOS.parent.mkdir(parents=True, exist_ok=True)
    archivo_temporal = ARCHIVO_DATOS.with_suffix(".tmp")

    try:
        with archivo_temporal.open("w", encoding="utf-8") as archivo:
            json.dump(datos, archivo, ensure_ascii=False, indent=2)
            archivo.write("\n")
            archivo.flush()
            os.fsync(archivo.fileno())
        os.replace(archivo_temporal, ARCHIVO_DATOS)
    except (OSError, TypeError) as error:
        try:
            archivo_temporal.unlink(missing_ok=True)
        except OSError:
            pass
        raise RuntimeError(f"No se pudieron guardar los datos del ERP: {error}") from error
