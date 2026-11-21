from sqlalchemy import select

from data.data import productos
from data.database import Base, abrir_sesion, obtener_engine
from models.db_models import ProductoDB


def main():
    Base.metadata.create_all(bind=obtener_engine())
    importados = 0
    existentes = 0

    with abrir_sesion() as sesion:
        for producto in productos:
            registro = sesion.scalar(
                select(ProductoDB).where(ProductoDB.codigo == producto["codigo"])
            )
            if registro:
                existentes += 1
                continue
            sesion.add(ProductoDB(**producto))
            importados += 1

    print("Esquema inicial de MySQL creado.")
    print(f"Productos importados desde el JSON local: {importados}.")
    print(f"Productos que ya existían y se conservaron: {existentes}.")


if __name__ == "__main__":
    main()
