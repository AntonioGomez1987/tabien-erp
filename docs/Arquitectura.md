# Arquitectura de TABien ERP

## Objetivo

Separar la interacción con la persona, las reglas del negocio y el acceso a datos.
Así podremos cambiar la consola por una API o cambiar JSON por MySQL sin mezclar
esos cambios con todas las reglas del ERP.

## Flujo de una acción

```text
Consola → Controlador ─┐
                        ├→ Servicio → Modelo y Repositorio → MySQL o JSON
API REST ───────────────┘
```

- **Vista:** muestra información y recoge entradas. No decide reglas del negocio.
- **API:** recibe solicitudes HTTP y valida su estructura; no accede directamente a la base.
- **Controlador:** recibe la acción de la vista y coordina la llamada al servicio.
- **Servicio:** aplica las reglas del negocio y coordina el repositorio.
- **Modelo:** representa un concepto del negocio y valida sus invariantes básicas.
- **Repositorio:** consulta y guarda datos, sin pedir entradas ni imprimir mensajes.
- **Persistencia:** los repositorios usan MySQL o JSON según la etapa de migración.

## Estructura actual

```text
controllers/   Coordinación entre vistas y servicios
data/          Colecciones compartidas y persistencia JSON
docs/          Arquitectura, modelo del negocio y manuales
models/        Modelos del dominio
repositories/  Acceso a colecciones y persistencia
services/      Reglas del negocio
views/         Entrada y salida por consola
```

Los flujos de productos, clientes, cuentas de cobro, producción, inventario,
pendientes y despachos ya siguen estas capas. Durante la producción, el servicio
asigna FIFO las unidades a pedidos pendientes y conserva la referencia del lote.
El usuario confirma si se entregaron: el servicio de despachos registra esa salida y
el pedido pasa a completado cuando no queda saldo por producir ni por entregar. La
misma entrega también se puede registrar más tarde desde el menú de pendientes,
incluyendo una cantidad parcial de un lote listo. El flujo de cuenta de cobro prepara
un modelo antes de guardarlo; el controlador muestra el resumen y solo si se confirma
el servicio registra la cuenta, descuenta inventario y crea los pendientes necesarios.
La consulta de despachos permite listar todos, buscar por cuenta e imprimir los datos
de etiqueta para un despacho seleccionado.

## Persistencia actual

Los catálogos oficiales de productos y clientes, incluidas sus sedes, se importan
desde el Excel de operación y se guardan en MySQL. El JSON ya no es fuente para
estos catálogos.
Las cuentas de cobro, los despachos y los pendientes continúan en `data/tabien.json`
mientras se migran. Producción e inventario por lotes ya usan MySQL. Los repositorios
y servicios conservan sus responsabilidades para que el cambio de persistencia no mezcle
almacenamiento con reglas del negocio. `main.py` es el punto de entrada en la raíz y
llama directamente a los controladores; los adaptadores de compatibilidad anteriores
se retiraron.

## Evolución

La API FastAPI ya expone operaciones CRUD de productos y clientes y reutiliza sus
servicios y repositorios. El siguiente paso es extenderla a otros módulos, completar
la migración de persistencia JSON a MySQL, crear un dashboard y evaluar funciones de
IA sobre procesos ya estables.
