## DA-001
Fecha

2026-07-19

Problema

Cada módulo almacenaba su propia información.

Decisión

Crear una capa Database.

Beneficio

Reducir el acoplamiento.

## DA-002

Eliminar ventas.py.

Motivo

El módulo cuentas_cobro.py reemplaza completamente el flujo de ventas.

Beneficios
Código más limpio.
Menor duplicidad.
Una única fuente de verdad para el proceso comercial.

## DA-004

### Título

Separar el flujo de productos en capas MVC y de negocio.

### Decisión

El flujo de productos usa una vista de consola, un controlador, un servicio,
el modelo `Producto` y `producto_repository`. Las capas se migrarán módulo por
módulo para mantener la aplicación utilizable durante la reestructuración.

### Motivo

Practicar una arquitectura mantenible y preparar las reglas del negocio para una
futura API, evitando que las vistas dependan directamente del almacenamiento.

## DA-003

### Título

Implementación del patrón Repository para el módulo Productos.

### Problema

El módulo `productos.py` accedía directamente a la lista `productos`, lo que generaba un fuerte acoplamiento entre la lógica del negocio y el almacenamiento de datos.

### Decisión

Se crea `producto_repository.py` como única capa autorizada para acceder a los datos de los productos.

### Beneficios

- Desacoplamiento.
- Mejor mantenibilidad.
- Preparación para migrar a JSON o MySQL.

## DA-005

### Título

Separar Cliente y Sede como modelos del dominio.

### Decisión

El registro de clientes se organiza en vista, controlador, servicio, modelos y
repositorio. `Cliente` contiene una colección de `Sede`, porque cada cliente puede
tener varias ubicaciones de entrega.

### Compatibilidad

El repositorio conserva diccionarios para el almacenamiento JSON. El módulo
`clientes.py` adapta temporalmente los modelos a diccionarios para que las cuentas
de cobro existentes puedan seguir seleccionando clientes y sedes.

## DA-006

### Título

Representar el inventario por lotes y conservar la salida FIFO.

### Decisión

Cada entrada se representa con `LoteInventario`. El servicio de inventario consume
los lotes en el orden en que fueron registrados, registra cada despacho y devuelve
la cantidad que no se pudo atender.

### Compatibilidad

`inventario.py` conserva adaptadores para que producción y cuentas de cobro puedan
seguir usando las operaciones existentes mientras se migran esos flujos.

## DA-007

### Título

Modelar el estado y la atención de pedidos pendientes.

### Decisión

`PedidoPendiente` separa el saldo pendiente por producir de las unidades reservadas
por lote que están listas para entregar. Producción atiende los pedidos en orden de
registro. La entrega física se confirma por separado y genera un despacho con el lote
y la fecha real; solo entonces se descuenta el saldo listo.

### Compatibilidad

`pendientes.py` conserva adaptadores para registrar y consultar pedidos desde los
módulos y scripts que todavía usan los imports históricos.

## DA-008

### Título

Usar un lote diario por producto y mostrar su producción acumulada.

### Decisión

Las producciones del mismo producto y fecha comparten lote. El historial conserva
cada orden y el resumen diario suma sus cantidades y valores. Las entradas de stock
con el mismo producto y lote se acumulan en una sola existencia.

## DA-009

### Título

Separar producción asignada de entrega al cliente.

### Decisión

La producción asigna unidades a pedidos pendientes en orden FIFO y registra el lote
reservado. Esas unidades quedan como `Listo para entregar`. El usuario confirma la
entrega y su fecha para crear despachos; los pedidos con saldo productivo o de entrega
mantienen el estado correspondiente. Los registros antiguos sin detalle de lote se
cargan con cero unidades listas, sin inventar despachos históricos.

La entrega posterior también se puede iniciar desde la consulta de pendientes. La
persona selecciona el pedido y lote, informa cantidad y fecha; el servicio valida el
saldo listo, registra el despacho y conserva cualquier remanente para otra entrega.

## DA-010

### Título

Separar el registro de cuentas de cobro por capas.

### Decisión

La vista recoge la entrada y muestra el resumen; el controlador coordina selecciones
y confirmación; `CuentaCobro` y `DetalleCuentaCobro` representan el documento; el
servicio valida, persiste y coordina el despacho FIFO y la creación de pendientes. El
precio de cada detalle queda como fotografía del precio vigente al crear la cuenta.

## DA-011

### Título

Separar el registro y consulta de despachos por capas.

### Decisión

`Despacho` representa la salida de producto por lote. El servicio concentra el registro
y las consultas; el repositorio accede a la colección persistida; el controlador y la
vista gestionan la lista general, búsqueda por cuenta y visualización de etiqueta.

## DA-012

### Título

Iniciar la migración gradual de persistencia a MySQL.

### Decisión

Usar SQLAlchemy 2 con PyMySQL, una URL local en `.env` y sesiones con transacciones.
Los catálogos, producción e inventario ya están migrados; los demás flujos siguen con
JSON hasta migrar sus respectivos repositorios y validar sus datos.

## DA-007

### Título

Importar los catálogos oficiales desde el Excel de operación.

### Decisión

Los productos, clientes y sedes iniciales se cargan desde las hojas `Productos` y
`Clientes` del libro Excel. Los datos de prueba del JSON no se migran a MySQL. Los
clientes con NIT se agrupan por NIT; si no hay NIT válido, se agrupan por razón social.

### Motivo

El Excel es el catálogo operativo real y el JSON contiene registros creados durante
las pruebas de desarrollo.

### Consecuencias

Las direcciones quedan vacías cuando el libro no las proporciona; los teléfonos se
conservan en cada sede. El importador requiere `openpyxl` y el reemplazo de datos
existentes exige la opción explícita `--reemplazar-catalogos`.

## DA-008

### Título

Guardar producción y saldos de inventario en MySQL.

### Decisión

Los repositorios de producción e inventario usan SQLAlchemy. La carga de producción
lee las órdenes disponibles en `Entradas`; el saldo inicial se lee de la hoja
`Inventario`, que refleja las salidas registradas en el libro al momento de la
importación. Los datos del JSON no se importan.
Los lotes se identifican por código de producto y lote, y mantienen su orden de
creación para el despacho FIFO.

### Motivo

Completar la persistencia del flujo de fabricación y disponibilidad sin perder los
registros que ya estaban en la consola.

### Consecuencias

Producción e inventario pasan a MySQL. La importación conserva las órdenes válidas,
genera los lotes mediante la misma regla que usa el ERP y usa el saldo de Excel como
inventario inicial.

## DA-013

### Título

Retirar adaptadores antiguos de la raíz.

### Decisión

Una vez que `main.py` y los demás módulos llamaron directamente a controladores,
servicios y repositorios, se eliminaron los adaptadores `clientes.py`,
`cuentas_cobro.py`, `despachos.py`, `inventario.py`, `menu.py`, `pendientes.py` y
`productos.py`. También se eliminó `facturas.py`, que solo contenía funciones vacías.
`main.py` se mantiene como punto de entrada.

### Motivo

Reducir archivos duplicados en la raíz y evitar confundirlos con las capas activas,
sin cambiar el flujo que ejecuta la aplicación.
