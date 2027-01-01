"""Pruebas automatizadas QA para la API REST de TABien ERP usando SQLite temporal."""

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
if str(RAIZ_PROYECTO) not in sys.path:
    sys.path.insert(0, str(RAIZ_PROYECTO))

from api.main import app
from data import database


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """Aísla cada prueba con una base SQLite temporal sin tocar MySQL real."""
    db_file = tmp_path / "tabien_qa.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file.as_posix()}")

    database.obtener_fabrica_sesiones.cache_clear()
    database.obtener_engine.cache_clear()
    engine = database.obtener_engine()
    database.Base.metadata.create_all(bind=engine)

    with TestClient(app) as test_client:
        yield test_client

    engine.dispose()
    database.obtener_fabrica_sesiones.cache_clear()
    database.obtener_engine.cache_clear()


def _cliente_valido(nit="900111222-3"):
    return {
        "razon_social": "Cliente QA SAS",
        "nit": nit,
        "telefono": "3001234567",
        "correo": "qa@example.com",
        "nombre_contacto": "QA Tester",
        "sedes": [
            {
                "nombre": "Sede principal",
                "direccion": "Calle 10 # 20-30",
                "telefono": "3001234567",
            }
        ],
    }


def test_health_check_ok(client):
    respuesta = client.get("/health")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"status": "ok"}


def test_crud_completo_cliente_y_sede(client):
    # Crear (201)
    creacion = client.post("/api/v1/clientes", json=_cliente_valido())
    assert creacion.status_code == 201
    cliente = creacion.json()
    cliente_id = cliente["id"]
    assert len(cliente["sedes"]) == 1

    # Listar (200)
    lista = client.get("/api/v1/clientes")
    assert lista.status_code == 200
    assert len(lista.json()) == 1

    # Consultar por ID (200)
    detalle = client.get(f"/api/v1/clientes/{cliente_id}")
    assert detalle.status_code == 200
    assert detalle.json()["nit"] == "900111222-3"

    # Reemplazar PUT (200)
    actualizado = _cliente_valido()
    actualizado["razon_social"] = "Cliente QA Editado SAS"
    put = client.put(f"/api/v1/clientes/{cliente_id}", json=actualizado)
    assert put.status_code == 200
    assert put.json()["razon_social"] == "Cliente QA Editado SAS"

    # Actualización parcial PATCH (200) y limpieza de correo con null
    patch = client.patch(
        f"/api/v1/clientes/{cliente_id}",
        json={"telefono": "3009998888", "correo": None},
    )
    assert patch.status_code == 200
    assert patch.json()["telefono"] == "3009998888"
    assert patch.json()["correo"] == ""

    # Eliminar (204) y confirmar 404 posterior
    borrado = client.delete(f"/api/v1/clientes/{cliente_id}")
    assert borrado.status_code == 204
    inexistente = client.get(f"/api/v1/clientes/{cliente_id}")
    assert inexistente.status_code == 404
    assert inexistente.json()["error"]["codigo"] == "not_found"


def test_cliente_nit_duplicado_devuelve_409(client):
    primero = client.post("/api/v1/clientes", json=_cliente_valido("900222333-4"))
    assert primero.status_code == 201

    duplicado = client.post("/api/v1/clientes", json=_cliente_valido("900222333-4"))
    assert duplicado.status_code == 409
    assert duplicado.json()["error"]["codigo"] == "conflict"


def test_cliente_correo_invalido_devuelve_422(client):
    datos = _cliente_valido("900333444-5")
    datos["correo"] = "no-es-un-correo"

    respuesta = client.post("/api/v1/clientes", json=datos)
    assert respuesta.status_code == 422
    cuerpo = respuesta.json()
    assert cuerpo["error"]["codigo"] == "validation_error"
    assert len(cuerpo["error"]["detalles"]) > 0


def test_crud_completo_producto_y_validacion(client):
    # Crear (201) y normalización de código a mayúsculas
    creacion = client.post(
        "/api/v1/productos",
        json={
            "codigo": "qa001",
            "nombre": "Empanada QA",
            "precio": 4000,
            "dias_vencimiento": 30,
        },
    )
    assert creacion.status_code == 201
    producto = creacion.json()
    producto_id = producto["id"]
    assert producto["codigo"] == "QA001"

    # Duplicado (409)
    duplicado = client.post(
        "/api/v1/productos",
        json={
            "codigo": "QA001",
            "nombre": "Empanada Repetida",
            "precio": 3500,
            "dias_vencimiento": 20,
        },
    )
    assert duplicado.status_code == 409

    # Precio inválido (422)
    invalido = client.post(
        "/api/v1/productos",
        json={
            "codigo": "QA002",
            "nombre": "Empanada Mala",
            "precio": 0,
            "dias_vencimiento": 20,
        },
    )
    assert invalido.status_code == 422

    # Actualizar PUT (200) y eliminar (204)
    put = client.put(
        f"/api/v1/productos/{producto_id}",
        json={
            "codigo": "QA001",
            "nombre": "Empanada QA Editada",
            "precio": 4500,
            "dias_vencimiento": 30,
        },
    )
    assert put.status_code == 200
    assert put.json()["precio"] == 4500
    assert client.delete(f"/api/v1/productos/{producto_id}").status_code == 204


def test_producciones_e_inventario_listan_vacio(client):
    r_prod = client.get("/api/v1/producciones")
    r_inv = client.get("/api/v1/inventario/lotes")
    assert r_prod.status_code == 200
    assert r_inv.status_code == 200
    assert r_prod.json() == []
    assert r_inv.json() == []
