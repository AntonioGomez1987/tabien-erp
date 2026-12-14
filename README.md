# TABien ERP

ERP de consola para registrar y consultar procesos de un pequeño negocio de
producción y venta de empanadas. Se desarrolla como proyecto de aprendizaje y
portafolio personal.

> El repositorio contiene el código de la aplicación, no el libro de Excel ni datos
> operativos del negocio. Para practicar, cada integrante puede crear productos y
> clientes ficticios desde el menú.

## Qué incluye

- Registro y consulta de productos, producción y lotes.
- Inventario por lote, con descuento FIFO al registrar una cuenta de cobro.
- Clientes y sedes de entrega.
- Cuentas de cobro, despachos y pedidos pendientes.
- Entregas completas o parciales de pedidos que ya están listos.

La aplicación de consola sigue siendo el flujo principal. FastAPI incluye una API
REST para productos y clientes; el dashboard y las funciones de IA son objetivos
futuros.

## Arquitectura

```text
Consola: main.py → controllers ─┐
                                ├→ services → models y repositories → MySQL o JSON
API REST: api/ ─────────────────┘
```

- `main.py`: punto de entrada y menú de la aplicación.
- `api/`: endpoints REST de productos y clientes; se inicia por separado de la consola.
- `controllers/`: coordinan una acción solicitada desde el menú.
- `services/`: aplican las reglas del negocio.
- `models/`: representan los conceptos y validaciones del dominio.
- `repositories/`: leen y guardan información.
- `views/`: muestran opciones y recogen datos por consola.
- `data/`: conexión a MySQL y soporte JSON para los módulos aún no migrados.
- `scripts/`: preparación de la base e importadores opcionales de Excel.
- `docs/`: manuales y decisiones de arquitectura.

### Persistencia actual

| Información | Dónde se guarda |
| --- | --- |
| Productos, clientes y sedes | MySQL |
| Producción e inventario por lotes | MySQL |
| Cuentas de cobro, despachos y pendientes | JSON local |

La aplicación está en una migración gradual a MySQL. No se debe asumir que todos los
módulos ya comparten una misma base de datos.

## Requisitos

- Python 3.10 o superior.
- MySQL 8 o superior, ejecutándose localmente o en un servidor al que tengas acceso.
- Git.

## Instalación desde cero

### 1. Clonar el repositorio y crear un entorno virtual

```bash
git clone https://github.com/AntonioGomez1987/tabien-erp.git
cd tabien-erp
python -m venv .venv
```

Activar el entorno virtual:

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Instalar dependencias:

```bash
python -m pip install -r requirements.txt
```

### 2. Crear una base de datos local

Conéctate a MySQL con una cuenta administradora y crea una base y un usuario para
esta aplicación. Cambia la contraseña de ejemplo por una propia:

```sql
CREATE DATABASE tabien_erp CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'tabien_app'@'127.0.0.1' IDENTIFIED BY 'elige_una_contrasena_local';
GRANT ALL PRIVILEGES ON tabien_erp.* TO 'tabien_app'@'127.0.0.1';
```

### 3. Configurar la conexión

Crea tu archivo local `.env` a partir de la plantilla:

```bash
# macOS / Linux
cp .env.example .env

# Windows PowerShell
Copy-Item .env.example .env
```

Edita `DATABASE_URL` en `.env` y reemplaza la contraseña de ejemplo por la que
configuraste en MySQL. **No compartas ni subas `.env` a GitHub.**

### 4. Crear las tablas e iniciar

Para empezar con una base vacía y usar datos ficticios:

```bash
python -m scripts.inicializar_mysql --solo-esquema
python main.py
```

Desde el menú registra un producto de prueba con la opción **12** y un cliente de
prueba con la opción **8**. Después puedes recorrer el flujo: producción (**2**),
inventario (**4**), cuenta de cobro (**10**) y despachos o pendientes (**6**, **7**).

## Importar datos propios desde Excel (opcional)

El repositorio no incluye el libro de Excel del negocio. Si tienes un libro propio
con las hojas requeridas, puedes importarlo localmente. No agregues ese archivo al
repositorio: puede contener clientes, sedes, ventas u otra información privada.

En una base de datos nueva, importa primero los catálogos y luego producción e
inventario:

```bash
python -m scripts.inicializar_mysql "/ruta/a/tu_libro.xlsm" --reemplazar-catalogos
python -m scripts.migrar_produccion_excel_mysql "/ruta/a/tu_libro.xlsm" --reemplazar-produccion-inventario
```

Estos comandos reemplazan los datos de sus respectivas tablas. Úsalos solo en una
base que puedas reinicializar o cuyos datos ya hayas respaldado. El libro debe tener
las hojas `Productos`, `Clientes`, `Entradas`, `Inventario` y `Salidas` con las
columnas que esperan los importadores.

## Comprobación de la conexión

```bash
python -m scripts.comprobar_conexion_db
```

## API REST para productos y clientes

Con MySQL configurado y las tablas creadas, inicia el servidor desde la raíz del
proyecto:

```bash
uvicorn api.main:app --reload
```

La documentación interactiva queda disponible en `http://127.0.0.1:8000/docs`.
Los endpoints usan el prefijo `/api/v1` y aceptan JSON. Productos y clientes tienen
operaciones `GET` (lista y detalle), `POST`, `PUT`, `PATCH` y `DELETE`. Las sedes se
crean y actualizan como parte del cliente. La API responde `201` al crear, `200` al
consultar o actualizar, `204` al eliminar, `404` si el registro no existe, `409` si
hay un código/NIT duplicado o si el registro tiene historial asociado, y `422` si
los datos enviados no pasan las validaciones. La API aún no tiene autenticación;
ejecútala solo en un entorno local.

Consulta [docs/API_REST.md](docs/API_REST.md) para ver las rutas, cuerpos JSON y
validaciones con ejemplos.

## Colaborar sin cambiar la versión principal

Clonar o descargar el repositorio no da permiso de escritura sobre el original. Para
proponer cambios, trabaja en una rama o en un fork y revisa los cambios antes de
integrarlos en `main`. No compartas credenciales, el archivo `.env`, bases de datos,
exportaciones JSON ni libros de operación.

La licencia del proyecto aún no está definida; debe acordarse entre sus autores
antes de autorizar otros usos.

## Documentación

Consulta `docs/Arquitectura.md`, `docs/API_REST.md`, `docs/Manual_Tecnico.md`, `docs/Manual_Usuario.md`,
`docs/Modelo_Negocio.md` y `docs/Roadmap.md` para más detalles.
