import sys
from pathlib import Path

import pytest

# Garante que app/app.py possa ser importado a partir da raiz do repositório
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))

from app import app  # noqa: E402


@pytest.fixture()
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_home_route(client):
    res = client.get("/")
    assert res.status_code == 200
    assert res.get_json() == {"message": "SecOps-LAB API rodando com sucesso!"}


def test_health_route(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok"}


def test_security_headers(client):
    res = client.get("/health")
    assert res.headers.get("X-Content-Type-Options") == "nosniff"
    assert res.headers.get("Content-Security-Policy") == "default-src 'self'"
    assert res.headers.get("Permissions-Policy") == "geolocation=(), microphone=()"
    assert res.headers.get("Cross-Origin-Resource-Policy") == "same-origin"
    assert "Server" not in res.headers


def test_not_found(client):
    res = client.get("/rota-inexistente")
    assert res.status_code == 404
    assert res.headers.get("X-Content-Type-Options") == "nosniff"