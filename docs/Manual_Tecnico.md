# Manual técnico

## Requisitos

- Python 3.10 o superior.
- Las dependencias están en `requirements.txt`.

## Ejecución

Desde la carpeta raíz del proyecto, ejecutar `python main.py`.

La API REST de productos y clientes se inicia aparte con
`uvicorn api.main:app --reload`. La configuración de rutas, validaciones y códigos
HTTP está en `docs/API_REST.md`.

## Persistencia actual

La producción y los lotes de inventario ya se guardan en MySQL. La importación inicial
puede leer las órdenes disponibles en la hoja `Entradas` y el saldo actual de la hoja
`Inventario`. No se migran los registros de producción del JSON. Cuentas de
cobro, despachos y pedidos pendientes siguen en JSON mientras se migran. Los catálogos
de productos, clientes y sedes también se guardan en MySQL.

Los repositorios que todavía usan JSON guardan cuentas de cobro, despachos y
pendientes. La escritura usa un archivo temporal y luego reemplaza el JSON para
reducir el riesgo de dejar un archivo incompleto si la aplicación se interrumpe
durante el guardado. La producción y el inventario se escriben en MySQL.

`data/tabien.json` todavía contiene datos de etapas anteriores. Para producción e
inventario, MySQL es el almacenamiento activo; el historial del JSON no se usa como
origen de la importación oficial.

## Estructura

- `views/` contiene las interacciones de consola.
- `controllers/` coordina las acciones de cada módulo.
- `models/` contiene los conceptos y validaciones del dominio.
- `services/` implementa las reglas de negocio.
- `repositories/` concentra el acceso a las colecciones.
- `data/data.py` carga y expone las colecciones compartidas.
- `data/storage.py` lee y escribe el archivo JSON.

## Conexión a MySQL

La aplicación usa SQLAlchemy 2 y PyMySQL. La URL de conexión se lee desde `DATABASE_URL`
en `.env`; no se guarda en el código ni se sube a Git. El usuario de aplicación tiene
permisos locales sobre `tabien_erp`. `data/database.py` crea el motor y ofrece sesiones
con transacciones que confirman los cambios cuando terminan correctamente y los revierten
si ocurre un error.

Los catálogos oficiales se leen de las hojas `Productos` y `Clientes` del Excel, en
modo de solo lectura. Para reemplazar los datos de prueba que ya están en MySQL,
ejecutar una sola vez desde la raíz del proyecto:

```bash
python -m pip install -r requirements.txt
python -m scripts.inicializar_mysql "/ruta/a/tu_libro.xlsm" --reemplazar-catalogos
```

Para crear solo las tablas y empezar con datos ficticios, usa
`python -m scripts.inicializar_mysql --solo-esquema`.

El comando solo permite reemplazar esos catálogos si no hay otras tablas en la base.
Agrupa las sedes por NIT; cuando falta el NIT o aparece como `0`, agrupa por razón
social y almacena el NIT vacío. Los teléfonos se conservan por sede y las direcciones
quedan vacías porque el Excel no las contiene. Los productos incompletos se omiten.
El plazo de vencimiento se fija en 50 días, según la fórmula de inventario del libro.
Para comprobar la conectividad desde el intérprete de PyCharm, ejecutar
`python -m scripts.comprobar_conexion_db`.

El inicializador de MySQL crea las tablas del esquema. La importación de producción
y saldo inicial se ejecuta con `python -m scripts.migrar_produccion_excel_mysql
"/ruta/a/tu_libro.xlsm" --reemplazar-produccion-inventario`. El script conserva las
cantidades del libro y regenera los lotes con la regla de producción del ERP. Las
salidas históricas sirven para establecer el saldo inicial; las nuevas cuentas de
cobro descuentan el inventario desde la aplicación.

Productos, clientes, cuentas de cobro, producción, inventario, pendientes y despachos
ya están separados en estas capas. `main.py` permanece en la raíz como punto de
entrada y llama directamente a los controladores. Los adaptadores antiguos de la raíz
se retiraron después de confirmar que el programa no los importa.

## Cuentas de cobro

La vista recoge fecha, cliente, sede, productos, domicilio y forma de pago. El
controlador coordina la selección y solicita al servicio preparar la cuenta. El modelo
valida el detalle y el total; se muestra un resumen antes de confirmar. Al guardar, el
servicio registra la cuenta, descuenta el inventario por FIFO y registra como pendiente
cualquier cantidad que no pudo salir. La fecha debe ingresarse como DD/MM/AAAA.

Las fechas de cuenta, producción y entrega se validan con dos dígitos para el día,
dos para el mes y cuatro para el año. También se rechazan fechas que no existen en
el calendario.

## Producción, pendientes y despacho

La producción se asigna primero a los pedidos pendientes más antiguos. Cada pedido
guarda las unidades listas agrupadas por lote, con fechas de fabricación y vencimiento.
Luego la consola pregunta si esas unidades ya se entregaron. Si la respuesta es sí,
se registra un despacho por pedido con el lote y la fecha indicada. Si la respuesta
es no, se conservan como listas para entregar y se ven en la consulta de pendientes.
La cantidad que no alcanzó a producirse permanece pendiente.

Si la entrega se realiza después, la opción 13 del menú lista cada pedido y lote
disponible. Se puede registrar una entrega parcial o total; el servicio valida el
saldo y conserva el remanente listo para otra entrega. Cada confirmación genera un
despacho asociado con su fecha y lote.

Los registros anteriores a este cambio no contienen reserva por lote. Se leen como
pedidos aún por producir según su saldo guardado; no se crean despachos retroactivos.

## Despachos

El modelo `Despacho` representa la salida de un lote. El servicio registra, lista y
busca despachos por cuenta; el controlador coordina las consultas y la vista imprime
la lista o los datos de etiqueta. En el menú, la opción 7 lista todos los despachos y
la opción 14 busca por número de cuenta y permite seleccionar un despacho para ver su
etiqueta.
