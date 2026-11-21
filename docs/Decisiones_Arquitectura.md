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
El catálogo de productos es el primer repositorio migrado; los demás repositorios
siguen con JSON hasta migrar sus respectivos flujos y validar sus datos.
