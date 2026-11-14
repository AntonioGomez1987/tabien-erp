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