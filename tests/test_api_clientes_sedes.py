from contextlib import contextmanager

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from api.main import app
from data.database import Base
from repositories import cliente_repository, sede_repository


@pytest.fixture
def api_client(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    fabrica_sesiones = sessionmaker(bind=engine, expire_on_commit=False)

    @contextmanager
    def abrir_sesion_pruebas():
        with fabrica_sesiones() as sesion:
            with sesion.begin():
                yield sesion

    monkeypatch.setattr(cliente_repository, "abrir_sesion", abrir_sesion_pruebas)
    monkeypatch.setattr(sede_repository, "abrir_sesion", abrir_sesion_pruebas)

    with TestClient(app) as cliente:
        yield cliente

    Base.metadata.drop_all(engine)
    engine.dispose()


def _crear_cliente(cliente, nit="900123456-7"):
    return cliente.post(
        "/api/clientes",
        json={
            "razon_social": "Empanadas de Prueba S.A.S.",
            "nit": nit,
            "telefono": "3001234567",
            "correo": "pruebas@example.com",
            "nombre_contacto": "Ana Prueba",
            "sedes": [
                {
                    "nombre": "Sede Principal",
                    "direccion": "Carrera 1 # 2-3",
                    "telefono": "3007654321",
                }
            ],
        },
    )


def test_crear_listar_y_consultar_cliente(api_client):
    respuesta_creacion = _crear_cliente(api_client)
    assert respuesta_creacion.status_code == 201
    cliente = respuesta_creacion.json()
    assert cliente["id"] > 0
    assert len(cliente["sedes"]) == 1
    assert cliente["sedes"][0]["cliente_id"] == cliente["id"]

    respuesta_lista = api_client.get("/api/clientes")
    assert respuesta_lista.status_code == 200
    assert respuesta_lista.json()[0]["nit"] == "900123456-7"

    respuesta_detalle = api_client.get(f"/api/clientes/{cliente['id']}")
    assert respuesta_detalle.status_code == 200
    assert respuesta_detalle.json()["razon_social"] == "Empanadas de Prueba S.A.S."


def test_actualizar_cliente_y_rechazar_nit_duplicado(api_client):
    cliente_a = _crear_cliente(api_client, "900000000-1").json()
    cliente_b = _crear_cliente(api_client, "900000000-2").json()

    respuesta = api_client.put(
        f"/api/clientes/{cliente_a['id']}",
        json={
            "razon_social": "Empanadas Actualizadas S.A.S.",
            "nit": "900000000-1",
            "telefono": "3019999999",
            "correo": "actualizado@example.com",
            "nombre_contacto": "Beatriz",
        },
    )
    assert respuesta.status_code == 200
    assert respuesta.json()["telefono"] == "3019999999"

    duplicado = api_client.put(
        f"/api/clientes/{cliente_b['id']}",
        json={
            "razon_social": "Otro Cliente",
            "nit": "900000000-1",
            "telefono": "",
            "correo": "",
            "nombre_contacto": "",
        },
    )
    assert duplicado.status_code == 409
    assert duplicado.json()["detail"]["codigo"] == "nit_duplicado"


def test_crud_de_sede_y_relacion_con_cliente(api_client):
    cliente = _crear_cliente(api_client).json()
    respuesta_creacion = api_client.post(
        f"/api/clientes/{cliente['id']}/sedes",
        json={
            "nombre": "Sede Centro",
            "direccion": "Carrera 10 # 20-30",
            "telefono": "6011234567",
        },
    )
    assert respuesta_creacion.status_code == 201
    sede = respuesta_creacion.json()
    assert sede["cliente_id"] == cliente["id"]

    respuesta_lista = api_client.get(f"/api/clientes/{cliente['id']}/sedes")
    assert respuesta_lista.status_code == 200
    assert len(respuesta_lista.json()) == 2
    assert sede["id"] in {registro["id"] for registro in respuesta_lista.json()}
    assert api_client.get(f"/api/sedes/{sede['id']}").status_code == 200

    respuesta_actualizacion = api_client.put(
        f"/api/sedes/{sede['id']}",
        json={
            "nombre": "Sede Norte",
            "direccion": "Calle 5 # 6-70",
            "telefono": "6017654321",
        },
    )
    assert respuesta_actualizacion.status_code == 200
    assert respuesta_actualizacion.json()["nombre"] == "Sede Norte"

    assert api_client.delete(f"/api/sedes/{sede['id']}").status_code == 204
    assert api_client.get(f"/api/sedes/{sede['id']}").status_code == 404


def test_eliminar_cliente_elimina_sus_sedes_relacionadas(api_client):
    cliente = _crear_cliente(api_client).json()
    sede_inicial = cliente["sedes"][0]
    sede = api_client.post(
        f"/api/clientes/{cliente['id']}/sedes",
        json={"nombre": "Sede a eliminar", "direccion": "Calle 1"},
    ).json()

    assert api_client.delete(f"/api/clientes/{cliente['id']}").status_code == 204
    assert api_client.get(f"/api/clientes/{cliente['id']}").status_code == 404
    assert api_client.get(f"/api/sedes/{sede['id']}").status_code == 404
    assert api_client.get(f"/api/sedes/{sede_inicial['id']}").status_code == 404


def test_respuestas_de_error_para_datos_invalidos_y_ids_inexistentes(api_client):
    invalido = api_client.post(
        "/api/clientes",
        json={"razon_social": "   ", "nit": "900000000-9"},
    )
    assert invalido.status_code == 422
    assert api_client.get("/api/clientes/999999").status_code == 404
    assert api_client.put(
        "/api/clientes/999999",
        json={"razon_social": "Cliente inexistente", "nit": "900999999-9"},
    ).status_code == 404
    assert api_client.delete("/api/sedes/999999").status_code == 404
