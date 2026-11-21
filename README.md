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
- Persistencia mixta durante la migración: productos en MySQL y otros módulos en JSON.

## Ejecutar el programa

Requiere Python 3.10 o superior. Las dependencias están en `requirements.txt`.
El catálogo de productos ya usa MySQL; los demás módulos se están migrando por
etapas y todavía guardan sus datos en JSON.

Desde la carpeta del proyecto:

```bash
python main.py
```

Para instalar dependencias y preparar la primera tabla en MySQL:

```bash
python -m pip install -r requirements.txt
python -m scripts.inicializar_mysql
python -m scripts.comprobar_conexion_db
```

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
