from data.database import comprobar_conexion


def main():
    try:
        conexion = comprobar_conexion()
    except Exception as error:
        print(f"No se pudo conectar a MySQL: {error}")
        return 1

    print("Conexión a MySQL correcta.")
    print("Versión:", conexion["version"])
    print("Base de datos:", conexion["base_datos"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
