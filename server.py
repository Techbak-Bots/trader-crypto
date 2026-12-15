"""Entrypoint do backend do dashboard: sobe a API FastAPI + o scheduler do
radar de notícias (B3 + cripto) num único processo.

Uso: python server.py
Depois exponha a porta (padrão 8000) à internet com um túnel (ex: ngrok) para
o frontend hospedado conseguir consultar a API.

HOST (padrão 0.0.0.0) define em qual interface escutar. A API não tem
autenticação: em servidor com IP público (VPS) use HOST=127.0.0.1 e acesse por
túnel SSH (`ssh -L 8000:127.0.0.1:8000 usuario@servidor`).
"""
import os

import uvicorn

if __name__ == "__main__":
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("src.api.app:app", host=host, port=port, reload=False)
