

import pytest
from app import app

@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

def test_health(client):
    response = client.get("/health")
    assert response.status_code == 201
    assert response.json["status"] == "healthy"
    assert response.json["lab_id"] == "7318"

def test_put_device_sem_nome(client):
    response = client.put(
        "/devices/device-7318",
        json={"status": "ativo"}
    )
    assert response.status_code == 400
    assert response.json["lab_id"] == "7318"

def test_put_device_com_nome(client):
    response = client.put(
        "/devices/device-7318",
        json={"nome": "Sensor 7318", "status": "ativo"}
    )
    assert response.status_code == 200
    assert response.headers["X-Lab-ID"] == "7318"

