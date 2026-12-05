# TABien ERP

Sistema de consola en Python para apoyar la producción y comercialización de
empanadas. El proyecto combina una necesidad operativa con el aprendizaje de
Python, diseño de software y desarrollo incremental.

## Funcionalidades

- Catálogo de productos.
- Registro de producción y lotes.
- Inventario con despacho FIFO.
- Clientes y sedes.
- Cuentas de cobro con selección de cliente, sede, productos y forma de pago.
- Despachos y pedidos pendientes.
- Asignación FIFO de producción a pedidos: quedan listos para entregar hasta confirmar el despacho.
- Registro posterior de entregas parciales o completas desde el menú de pendientes.
- Consulta de despachos por cuenta y datos de etiqueta por lote.
- Persistencia mixta durante la migración: catálogos, producción e inventario en MySQL;
  cuentas de cobro, despachos y pendientes continúan en JSON.

## Ejecutar el programa

Requiere Python 3.10 o superior. Las dependencias están en `requirements.txt`.
Los catálogos oficiales de productos, clientes y sedes se importan desde el Excel a
MySQL. Los datos de prueba que quedaron en el JSON no se usan como catálogo.
Producción e inventario ya guardan sus datos en MySQL. Cuentas de cobro, despachos y
pendientes siguen en JSON mientras se migran por etapas.

Desde la carpeta del proyecto:

```bash
python main.py
```

Para instalar dependencias y configurar los catálogos iniciales en MySQL:

```bash
python -m pip install -r requirements.txt
python -m scripts.inicializar_mysql "/ruta/al/CDC0001.xlsm" --reemplazar-catalogos
python -m scripts.comprobar_conexion_db
```

La opción `--reemplazar-catalogos` elimina únicamente las tablas `productos`,
`clientes` y `sedes` existentes antes de cargarlas desde el Excel. Se usa una sola
vez para sustituir los catálogos de prueba que ya estaban en MySQL.

El esquema también incluye producción e inventario en MySQL. La importación inicial
lee las órdenes 1 a 110 de `Entradas` y toma el saldo disponible de la hoja `Inventario`,
calculado con las salidas hasta la cuenta `CDC0518`. Los registros de prueba del JSON
no son el origen de esa carga.

Para cargar o reemplazar esa información inicial:

```bash
python -m scripts.migrar_produccion_excel_mysql "/ruta/al/CDC0001.xlsm" --reemplazar-produccion-inventario
```

El comando genera los lotes con la misma regla que usa el registro de producción y
conserva el saldo calculado por el Excel. Solo debe ejecutarse para cargar o sustituir
el conjunto inicial de producción e inventario.

La conexión se configura en `.env`, creado a partir de `.env.example`. Ese archivo
contiene una credencial local y está excluido de Git.

## Arquitectura

Los flujos de productos, clientes, cuentas de cobro, producción, inventario,
pendientes y despachos ya están
separados en estas capas:

```text
Vista → Controlador → Servicio → Modelo y Repositorio → Persistencia
```

- `views/`: interacción por consola.
- `controllers/`: coordinación de las acciones.
- `services/`: reglas del negocio.
- `models/`: conceptos del dominio.
- `repositories/`: acceso a los datos.
- `data/`: configuración de MySQL y persistencia JSON de módulos aún no migrados.
- `docs/`: arquitectura, decisiones y manuales.

Las producciones del mismo producto y día se muestran acumuladas en un solo
resumen; cada orden de producción se conserva en el historial y comparte el lote
diario del producto.

Al registrar producción, las unidades se asignan primero a los pedidos pendientes
más antiguos. El programa pregunta si ya se entregaron: al confirmar, guarda los
despachos con lote y fecha; si aún no se entregaron, aparecen como **Listo para
entregar** en la consulta de pendientes. El saldo que no alcanzó a producirse
continúa como pendiente.

Si la entrega ocurre después, la opción **Registrar entrega de pedido listo** permite
seleccionar el pedido y lote, indicar cuántas unidades se entregan y registrar la fecha.

Las cuentas de cobro y los despachos ya usan el flujo por capas. Algunos archivos de
la raíz se conservan como adaptadores para mantener compatibilidad con imports antiguos.

## Ruta del proyecto

1. Consolidar la aplicación de consola y completar la separación por capas.
2. Migrar la persistencia a MySQL.
3. Exponer los casos de uso mediante FastAPI.
4. Crear un dashboard.
5. Evaluar funciones de IA sobre los procesos y datos del ERP.

Consulta `docs/` para conocer el modelo del negocio, las decisiones de arquitectura
y la documentación técnica.
