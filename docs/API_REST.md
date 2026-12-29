# API REST de TABien ERP

## Iniciar

Desde la raíz del proyecto, con MySQL configurado en `.env` y las tablas creadas:

```bash
uvicorn api.main:app --reload
```

La interfaz interactiva de OpenAPI queda en `http://127.0.0.1:8000/docs` y el JSON
de OpenAPI en `http://127.0.0.1:8000/openapi.json`. El servidor de desarrollo escucha
en la máquina local por defecto. La API todavía no tiene autenticación; no debe
exponerse a Internet.

Todas las rutas usan el prefijo `/api/v1` y JSON.

La especificación OpenAPI describe cada ruta, los campos de entrada y salida, y
los códigos HTTP. Se puede consultar en `/openapi.json` o explorar visualmente en
`/docs`. El contrato no depende de React ni de Angular: ambos pueden consumir las
mismas rutas HTTP y el mismo JSON.

## Productos

| Método | Ruta | Resultado |
| --- | --- | --- |
| `POST` | `/api/v1/productos` | Crea un producto (`201`). |
| `GET` | `/api/v1/productos` | Lista productos (`200`). |
| `GET` | `/api/v1/productos/{id}` | Consulta un producto (`200` o `404`). |
| `PUT` | `/api/v1/productos/{id}` | Reemplaza todos sus campos (`200`). |
| `PATCH` | `/api/v1/productos/{id}` | Actualiza solo los campos enviados (`200`). |
| `DELETE` | `/api/v1/productos/{id}` | Elimina si no tiene movimientos (`204` o `409`). |

Ejemplo de creación:

```json
{
  "codigo": "ET001",
  "nombre": "Empanada de prueba",
  "precio": 3400,
  "dias_vencimiento": 50
}
```

El código se convierte a mayúsculas y debe tener letras seguidas de números. El
precio y los días de vencimiento deben ser enteros positivos.

Respuesta de creación (`201`):

```json
{
  "id": 12,
  "codigo": "ET001",
  "nombre": "Empanada de prueba",
  "precio": 3400,
  "dias_vencimiento": 50
}
```

## Clientes y sedes

| Método | Ruta | Resultado |
| --- | --- | --- |
| `POST` | `/api/v1/clientes` | Crea un cliente con una o más sedes (`201`). |
| `GET` | `/api/v1/clientes` | Lista clientes y sedes (`200`). |
| `GET` | `/api/v1/clientes/{id}` | Consulta un cliente (`200` o `404`). |
| `PUT` | `/api/v1/clientes/{id}` | Reemplaza los datos y todas las sedes (`200`). |
| `PATCH` | `/api/v1/clientes/{id}` | Actualiza los campos enviados; si se envía `sedes`, las reemplaza (`200`). |
| `DELETE` | `/api/v1/clientes/{id}` | Elimina cliente y sedes si no tienen historial (`204` o `409`). |

Ejemplo de creación:

```json
{
  "razon_social": "Cliente de prueba SAS",
  "nit": "900123456-7",
  "telefono": "3000000000",
  "correo": "compras@example.com",
  "nombre_contacto": "Persona de prueba",
  "sedes": [
    {
      "nombre": "Sede principal",
      "direccion": "Calle de prueba 123",
      "telefono": "3000000000"
    }
  ]
}
```

El cliente requiere NIT y al menos una sede; cada sede nueva requiere nombre y
dirección. El correo, si se envía, debe tener formato válido. En `PATCH`, omitir
`correo` conserva el valor actual y enviar `"correo": null` lo limpia.

## Producciones e inventario

| Método | Ruta | Resultado |
| --- | --- | --- |
| `GET` | `/api/v1/producciones` | Lista los registros de producción (`200`). |
| `GET` | `/api/v1/producciones/{id}` | Consulta una producción (`200` o `404`). |
| `PUT` | `/api/v1/producciones/{id}` | Actualiza orden, cantidad y fecha de fabricación (`200`, `404`, `409` o `422`). |
| `GET` | `/api/v1/inventario/lotes` | Lista los saldos actuales de inventario por lote (`200`). |

La edición de producción recalcula el vencimiento y actualiza el inventario en la
misma transacción. Solo se permite si el lote no tiene reservas ni despachos y el
saldo coincide con la cantidad registrada como producida. El formato de fecha es
`DD/MM/AAAA`.

Ejemplo de actualización:

```json
{
  "orden": "110",
  "cantidad": 105,
  "fecha_fabricacion": "24/11/2026"
}
```

La lista de inventario devuelve el saldo actual por lote, incluyendo unidades
disponibles después de los despachos:

```json
{
  "codigo": "ET001",
  "cantidad": 15,
  "lote": "26112401",
  "fecha_fabricacion": "24/11/2026",
  "fecha_vencimiento": "13/01/2027"
}
```

El registro de nuevas producciones sigue disponible en la consola; la API no
ofrece todavía un endpoint `POST` de producción.

## Códigos HTTP

- `200 OK`: consulta o actualización completada.
- `201 Created`: registro creado.
- `204 No Content`: eliminación completada; la respuesta no incluye JSON.
- `404 Not Found`: el ID no existe.
- `409 Conflict`: código o NIT duplicado, o historial que impide eliminar.
- `422 Unprocessable Entity`: estructura o reglas de los datos no válidas.
- `503 Service Unavailable`: la base de datos no está disponible.

Los errores de la API tienen una estructura común para que el frontend pueda
mostrar el mensaje y, cuando corresponda, asociar los detalles a campos del
formulario:

```json
{
  "error": {
    "codigo": "validation_error",
    "mensaje": "La solicitud contiene datos no válidos.",
    "detalles": [
      {"campo": "precio", "mensaje": "Input should be greater than 0"}
    ]
  }
}
```

`detalles` puede ser una lista vacía cuando el error no corresponde a un campo.
El `DELETE` exitoso devuelve `204` y no tiene cuerpo. Un `409` al eliminar indica
que el registro está relacionado con historial del ERP; el frontend debe mostrar
el mensaje recibido y no asumir que se borró.

## Conexión desde un frontend

Guarda el origen del servidor (sin `/api/v1`) en una configuración del frontend,
por ejemplo `API_BASE_URL = "http://127.0.0.1:8000"`. Luego agrega `/api/v1` y la
ruta del recurso. La pantalla de productos usa `/productos`; la de clientes usa
`/clientes`. Las operaciones reciben y devuelven
JSON, salvo el `DELETE` exitoso, que no devuelve contenido. Al iniciar el servidor
en el mismo computador se puede usar `http://127.0.0.1:8000`. Para acceder desde
un teléfono u otro computador de la red local habrá que iniciar el servidor
escuchando en la red y usar la dirección IP del computador; además, se deberá
configurar CORS para el origen concreto del frontend. Esa configuración se deja
para cuando el equipo elija su framework y dónde ejecutará la interfaz.

Ejemplo de llamada HTTP equivalente desde cualquier framework:

```javascript
const respuesta = await fetch(`${API_BASE_URL}/api/v1/productos`);
if (!respuesta.ok) {
  const problema = await respuesta.json();
  throw new Error(problema.error?.mensaje ?? "No se pudieron cargar los productos");
}
const productos = await respuesta.json();
```

Las validaciones de forma se hacen con esquemas Pydantic. Las reglas del negocio
permanecen en `services/`, y los cambios de datos pasan por `repositories/` y por las
transacciones de `data/database.py`.
