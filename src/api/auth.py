"""Proteção opcional do endpoint que gasta cota da Groq (POST .../scan).

Se `DASHBOARD_API_KEY` estiver definida no .env, o cliente precisa enviar a
mesma chave no cabeçalho `X-API-Key`. Sem a variável, o endpoint continua
aberto (comportamento anterior) e um aviso é registrado — por isso o `server.py`
escuta só em 127.0.0.1 por padrão.
"""
import hmac
import logging
import os

from fastapi import Header, HTTPException

log = logging.getLogger("api.auth")


def api_key_configured() -> bool:
    return bool(os.environ.get("DASHBOARD_API_KEY", "").strip())


def require_api_key(x_api_key: str | None = Header(default=None)) -> None:
    expected = os.environ.get("DASHBOARD_API_KEY", "").strip()
    if not expected:
        return
    if not x_api_key or not hmac.compare_digest(x_api_key, expected):
        raise HTTPException(status_code=401, detail="Chave de API ausente ou inválida")
