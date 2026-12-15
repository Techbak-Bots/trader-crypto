import pytest
from fastapi.testclient import TestClient

from src.api.app import app
from src.api import auth
from src.api.routers import markets as markets_router


class _Cfg:
    groq_api_key = "k"
    model = "m"
    telegram_bot_token = ""
    telegram_chat_id = ""
    markets = []


@pytest.fixture()
def client(monkeypatch):
    # nenhum job real nem chamada à Groq: só o roteamento e a autenticação
    monkeypatch.setattr(markets_router, "load_news_config", lambda: _Cfg())
    return TestClient(app)  # sem `with`: não dispara o startup/scheduler


def test_scan_sem_chave_configurada_segue_aberto(client, monkeypatch):
    monkeypatch.delenv("DASHBOARD_API_KEY", raising=False)
    # passa da autenticação e cai no 404 do mercado não configurado
    assert client.post("/api/markets/crypto/scan").status_code == 404


def test_scan_exige_chave_quando_configurada(client, monkeypatch):
    monkeypatch.setenv("DASHBOARD_API_KEY", "segredo")
    assert client.post("/api/markets/crypto/scan").status_code == 401
    assert client.post("/api/markets/crypto/scan", headers={"X-API-Key": "errada"}).status_code == 401
    assert client.post("/api/markets/crypto/scan", headers={"X-API-Key": "segredo"}).status_code == 404


def test_endpoints_de_leitura_continuam_abertos(client, monkeypatch):
    monkeypatch.setenv("DASHBOARD_API_KEY", "segredo")
    assert client.get("/api/markets").status_code == 200


def test_api_key_configured(monkeypatch):
    monkeypatch.setenv("DASHBOARD_API_KEY", "  ")
    assert auth.api_key_configured() is False
    monkeypatch.setenv("DASHBOARD_API_KEY", "x")
    assert auth.api_key_configured() is True
