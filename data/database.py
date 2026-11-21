"""Configuración de SQLAlchemy para la futura persistencia en MySQL."""

import os
from contextlib import contextmanager
from functools import lru_cache

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker


load_dotenv()


class Base(DeclarativeBase):
    """Clase base de los modelos relacionales del ERP."""


@lru_cache(maxsize=1)
def obtener_engine():
    database_url = os.getenv("DATABASE_URL", "").strip()
    if not database_url:
        raise RuntimeError(
            "Falta DATABASE_URL. Crea el archivo .env a partir de .env.example."
        )
    return create_engine(
        database_url,
        pool_pre_ping=True,
        pool_recycle=3600,
    )


@lru_cache(maxsize=1)
def obtener_fabrica_sesiones():
    return sessionmaker(bind=obtener_engine(), expire_on_commit=False)


@contextmanager
def abrir_sesion():
    """Abre una sesión y confirma o revierte sus cambios como una transacción."""
    fabrica_sesiones = obtener_fabrica_sesiones()
    with fabrica_sesiones() as sesion:
        with sesion.begin():
            yield sesion


def comprobar_conexion():
    """Devuelve la versión de MySQL y el nombre de la base conectada."""
    with obtener_engine().connect() as conexion:
        version, nombre_base = conexion.execute(
            text("SELECT VERSION(), DATABASE()")
        ).one()
    return {"version": version, "base_datos": nombre_base}
