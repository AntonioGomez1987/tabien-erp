# Manual técnico

## Requisitos

- Python 3.10 o superior.
- Las dependencias están en `requirements.txt`.

## Ejecución

Desde la carpeta raíz del proyecto, ejecutar `python main.py`.

## Persistencia actual

Clientes, producciones, lotes de inventario, cuentas de cobro, despachos y pedidos
pendientes siguen en `data/tabien.json`. El archivo se crea al guardar el primer
cambio. Si aún no existe, se carga el catálogo inicial de productos y las demás
colecciones comienzan vacías. El catálogo de productos ya se guarda en MySQL.

Los repositorios persisten los nuevos registros. Las operaciones que modifican
cantidades de inventario o el estado de pedidos pendientes guardan también esos
cambios. La escritura usa un archivo temporal y luego reemplaza el JSON para reducir
el riesgo de dejar un archivo incompleto si la aplicación se interrumpe durante el
guardado.

Para hacer una copia de seguridad, cerrar el programa y copiar `data/tabien.json`.
Para restaurar, reemplazar ese archivo con la copia mientras el programa está cerrado.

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

Para inicializar el esquema del catálogo desde el JSON local, ejecutar
`python -m scripts.inicializar_mysql`. Para comprobar la conectividad desde el mismo
intérprete configurado en PyCharm, ejecutar `python -m scripts.comprobar_conexion_db`.

Productos, clientes, cuentas de cobro, producción, inventario, pendientes y despachos
ya están separados en estas capas. `despachos.py` se conserva como adaptador de
compatibilidad; `main.py` llama directamente a su controlador.

## Cuentas de cobro

La vista recoge fecha, cliente, sede, productos, domicilio y forma de pago. El
controlador coordina la selección y solicita al servicio preparar la cuenta. El modelo
valida el detalle y el total; se muestra un resumen antes de confirmar. Al guardar, el
servicio registra la cuenta, descuenta el inventario por FIFO y registra como pendiente
cualquier cantidad que no pudo salir. La fecha debe ingresarse como DD/MM/AAAA.
`cuentas_cobro.py` queda como adaptador para
mantener compatible el import histórico; `main.py` ya llama al controlador.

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
