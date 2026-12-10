# API REST de TABien ERP

La API expone operaciones para clientes y sedes de entrega, relacionadas por
`sedes.cliente_id`. Funciona aparte del programa de consola (`main.py`) y usa la
conexión MySQL definida en `.env`.

## Iniciar en Windows

Desde la carpeta raíz, con MySQL activo, `.env` configurado y el esquema creado:

```powershell
.\.venv\Scripts\python.exe -m uvicorn api.main:app --reload
```

Swagger está en `http://127.0.0.1:8000/docs`; el estado del proceso se consulta en
`http://127.0.0.1:8000/health`. La API no crea tablas al iniciar. Si hace falta,
prepara el esquema con `python -m scripts.inicializar_mysql --solo-esquema`.

## Datos y rutas

Al crear un cliente se envían `razon_social`, `nit` y al menos una sede inicial. Se
puede incluir `telefono`, `correo` y `nombre_contacto`; el NIT debe ser único. Una
sede requiere `nombre` y `direccion`; `telefono` es opcional. La API asigna
identificadores y devuelve `id` y `cliente_id` para cada sede. Al actualizar un
cliente se envían sus campos comerciales; las sedes se modifican por sus propias
rutas.

| Método | Ruta | Resultado normal |
| --- | --- | --- |
| `GET` | `/api/clientes` | Lista de clientes (`200`) |
| `POST` | `/api/clientes` | Cliente creado (`201`) |
| `GET` | `/api/clientes/{cliente_id}` | Cliente encontrado (`200`) |
| `PUT` | `/api/clientes/{cliente_id}` | Cliente actualizado (`200`) |
| `DELETE` | `/api/clientes/{cliente_id}` | Eliminado sin cuerpo (`204`) |
| `GET` | `/api/clientes/{cliente_id}/sedes` | Sedes del cliente (`200`) |
| `POST` | `/api/clientes/{cliente_id}/sedes` | Sede creada (`201`) |
| `GET` | `/api/sedes/{sede_id}` | Sede encontrada (`200`) |
| `PUT` | `/api/sedes/{sede_id}` | Sede actualizada (`200`) |
| `DELETE` | `/api/sedes/{sede_id}` | Eliminada sin cuerpo (`204`) |

`PUT` reemplaza todos los campos editables; hay que enviar los campos obligatorios.
Los identificadores deben ser enteros positivos.

## Errores

- `404`: cliente o sede inexistente.
- `409`: el NIT ya está registrado para otro cliente.
- `422`: FastAPI rechazó datos que no cumplen el esquema (por ejemplo, un campo
  obligatorio ausente).
- `500`: error de persistencia, con un mensaje genérico que no revela credenciales.

FastAPI usa `422` para la validación automática. Si el ACA exige `400` para ese
caso, se debe ajustar centralmente. Al borrar un cliente, el modelo actual borra
también sus sedes asociadas (`cascade` y `ON DELETE CASCADE`).

El acceso desde el navegador se limita a los orígenes indicados en `CORS_ORIGINS`.
La plantilla permite puertos locales comunes (3000, 5173 y 4200); al desplegar,
reemplaza esa lista por el origen real del frontend.

## Pruebas automatizadas

Las pruebas usan una base SQLite temporal en memoria, no MySQL ni la VM:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

## Postman

Importa `docs/postman/TABien-ERP-API.postman_collection.json` y configura un
Environment con `baseUrl` igual a `http://127.0.0.1:8000`. La colección genera y
guarda los identificadores que necesita para las solicitudes siguientes.
