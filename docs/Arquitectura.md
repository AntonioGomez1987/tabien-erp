# Arquitectura de Tabien ERP

## Objetivo

Separar los flujos de consola, las reglas del negocio, el acceso a datos y la
persistencia para permitir que el almacenamiento evolucione sin rehacer los
módulos de operación.

## Arquitectura actual

```text
main.py
  └── módulos de operación (productos, clientes, producción, cuentas, etc.)
        └── repositories/
              └── data/data.py (colecciones compartidas)
                    └── data/storage.py (JSON en data/tabien.json)
```

Los datos se cargan al iniciar y se guardan cuando se crean registros o se
actualizan existencias y pedidos pendientes. Si el archivo JSON no existe, el
sistema inicia con el catálogo de productos de ejemplo y las demás colecciones
vacías.

## Módulos de negocio

- Productos
- Clientes y sedes
- Producción
- Inventario con salida FIFO
- Cuentas de cobro
- Despachos
- Pedidos pendientes

## Responsabilidades

- Los módulos de operación coordinan las acciones y la interacción por consola.
- `repositories/` centraliza las lecturas y escrituras de las colecciones.
- `data/data.py` expone las colecciones compartidas.
- `data/storage.py` carga y guarda las colecciones como JSON.
- `services/` está reservado para reglas de negocio desacopladas; su extracción
  desde los módulos actuales queda pendiente.

## Evolución

La siguiente etapa es completar la validación y los casos de uso del MVP de
consola. Después se puede migrar la persistencia a MySQL y exponer los casos de
uso mediante FastAPI.
