# Arquitectura de TABien ERP

## Objetivo

Separar la interacción con la persona, las reglas del negocio y el acceso a datos.
Así podremos cambiar la consola por una API o cambiar JSON por MySQL sin mezclar
esos cambios con todas las reglas del ERP.

## Flujo de una acción

```text
Vista de consola → Controlador → Servicio → Modelo y Repositorio → JSON
```

- **Vista:** muestra información y recoge entradas. No decide reglas del negocio.
- **Controlador:** recibe la acción de la vista y coordina la llamada al servicio.
- **Servicio:** aplica las reglas del negocio y coordina el repositorio.
- **Modelo:** representa un concepto del negocio y valida sus invariantes básicas.
- **Repositorio:** consulta y guarda datos, sin pedir entradas ni imprimir mensajes.
- **Persistencia:** `data/storage.py` carga y guarda las colecciones en JSON.

## Estructura actual

```text
controllers/   Coordinación entre vistas y servicios
data/          Colecciones compartidas y persistencia JSON
docs/          Arquitectura, modelo del negocio y manuales
models/        Modelos del dominio (actualmente Producto)
repositories/  Acceso a colecciones y persistencia
services/      Reglas del negocio (actualmente catálogo de productos)
views/         Entrada y salida por consola
```

Los flujos de productos, clientes, producción, inventario y pendientes ya siguen
estas capas. Durante la producción, el servicio asigna FIFO las unidades a pedidos
pendientes y conserva la referencia del lote. El usuario confirma si se entregaron:
el servicio de despachos registra esa salida y el pedido pasa a completado cuando
no queda saldo por producir ni por entregar. Cuentas de cobro y despachos aún tienen
partes de lógica en archivos de raíz; se migrarán gradualmente. `clientes.py`,
`inventario.py` y `pendientes.py` conservan adaptadores donde siguen siendo necesarios.
La misma entrega también se puede registrar más tarde desde el menú de pendientes,
incluyendo una cantidad parcial de un lote listo.

## Persistencia actual

Las colecciones se cargan desde `data/tabien.json`. Si el archivo no existe, el
sistema usa el catálogo inicial de productos y empieza las demás colecciones vacías.
Los repositorios guardan registros y los servicios de inventario y pendientes
guardan también sus modificaciones.

## Evolución

Primero se consolidará la aplicación de consola y sus reglas. Después se podrá
reemplazar la persistencia JSON por MySQL, exponer los servicios mediante FastAPI,
crear un dashboard y evaluar funciones de IA sobre procesos ya estables.
