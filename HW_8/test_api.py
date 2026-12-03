import pytest
from fastapi.testclient import TestClient

from hw_8.api import create_app


@pytest.fixture(scope="module")
def client():
    return TestClient(create_app())


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"


def test_predict(client):
    response = client.post("/predict", json={"orders": [[2, 62], [5, 175]]})
    assert response.json()["rubles"] == pytest.approx([24.74, 835.38], abs=0.1)


@pytest.mark.parametrize("orders", [[], [[1]], [[0, 100]]])
def test_invalid(client, orders):
    assert client.post("/predict", json={"orders": orders}).status_code == 422
