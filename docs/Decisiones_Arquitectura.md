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
