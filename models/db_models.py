"""Modelos relacionales de SQLAlchemy, separados de los modelos de dominio."""

from datetime import date

from sqlalchemy import Date, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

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


class ClienteDB(Base):
    """Cliente comercial almacenado en MySQL."""

    __tablename__ = "clientes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    razon_social: Mapped[str] = mapped_column(String(180))
    nit: Mapped[str | None] = mapped_column(
        String(40), unique=True, index=True, nullable=True
    )
    telefono: Mapped[str] = mapped_column(String(40), default="")
    correo: Mapped[str] = mapped_column(String(180), default="")
    nombre_contacto: Mapped[str] = mapped_column(String(150), default="")
    sedes: Mapped[list["SedeDB"]] = relationship(
        back_populates="cliente",
        cascade="all, delete-orphan",
        order_by="SedeDB.id",
    )

    def a_diccionario(self):
        return {
            "id": self.id,
            "razon_social": self.razon_social,
            "nit": self.nit or "",
            "telefono": self.telefono,
            "correo": self.correo,
            "nombre_contacto": self.nombre_contacto,
            "sedes": [sede.a_diccionario() for sede in self.sedes],
        }


class SedeDB(Base):
    """Sede de entrega perteneciente a un cliente."""

    __tablename__ = "sedes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    cliente_id: Mapped[int] = mapped_column(
        ForeignKey("clientes.id", ondelete="CASCADE"), index=True
    )
    nombre: Mapped[str] = mapped_column(String(150))
    direccion: Mapped[str] = mapped_column(String(240), default="")
    telefono: Mapped[str] = mapped_column(String(40), default="")
    cliente: Mapped[ClienteDB] = relationship(back_populates="sedes")

    def a_diccionario(self):
        return {
            "nombre": self.nombre,
            "direccion": self.direccion,
            "telefono": self.telefono,
        }


class ProduccionDB(Base):
    """Registro histórico de una orden o movimiento de producción."""

    __tablename__ = "producciones"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    orden: Mapped[str] = mapped_column(String(40), default="")
    codigo: Mapped[str] = mapped_column(String(30), index=True)
    nombre: Mapped[str] = mapped_column(String(150))
    cantidad: Mapped[int] = mapped_column(Integer)
    fecha_fabricacion: Mapped[date] = mapped_column(Date, index=True)
    lote: Mapped[str] = mapped_column(String(40), index=True)
    fecha_vencimiento: Mapped[date] = mapped_column(Date)
    valor_lote: Mapped[int] = mapped_column(Integer)

    def a_diccionario(self):
        return {
            "id": self.id,
            "orden": self.orden,
            "codigo": self.codigo,
            "nombre": self.nombre,
            "cantidad": self.cantidad,
            "fecha_fabricacion": self.fecha_fabricacion.strftime("%d/%m/%Y"),
            "lote": self.lote,
            "fecha_vencimiento": self.fecha_vencimiento.strftime("%d/%m/%Y"),
            "valor_lote": self.valor_lote,
        }


class LoteInventarioDB(Base):
    """Saldo actual de un lote; su código se conserva aunque ya no esté en catálogo."""

    __tablename__ = "inventario_lotes"
    __table_args__ = (
        UniqueConstraint("codigo", "lote", name="uq_inventario_codigo_lote"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    codigo: Mapped[str] = mapped_column(String(30), index=True)
    cantidad: Mapped[int] = mapped_column(Integer)
    lote: Mapped[str] = mapped_column(String(40))
    fecha_fabricacion: Mapped[date] = mapped_column(Date, index=True)
    fecha_vencimiento: Mapped[date] = mapped_column(Date)

    def a_diccionario(self):
        return {
            "id": self.id,
            "codigo": self.codigo,
            "cantidad": self.cantidad,
            "lote": self.lote,
            "fecha_fabricacion": self.fecha_fabricacion.strftime("%d/%m/%Y"),
            "fecha_vencimiento": self.fecha_vencimiento.strftime("%d/%m/%Y"),
        }
