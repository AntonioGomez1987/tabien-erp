"""Modelos relacionales de SQLAlchemy, separados de los modelos de dominio."""

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from data.database import Base


class ProductoDB(Base):
    """Fila de catálogo de productos almacenada en MySQL."""

    __tablename__ = "productos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    codigo: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    nombre: Mapped[str] = mapped_column(String(150))
    precio: Mapped[int] = mapped_column(Integer)
    dias_vencimiento: Mapped[int] = mapped_column(Integer)

    def a_diccionario(self):
        return {
            "id": self.id,
            "codigo": self.codigo,
            "nombre": self.nombre,
            "precio": self.precio,
            "dias_vencimiento": self.dias_vencimiento,
        }
