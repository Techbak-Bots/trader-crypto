"""Entrypoint do backend do dashboard: sobe a API FastAPI + o scheduler do
radar de notícias (B3 + cripto) num único processo.

Uso: python server.py
Depois exponha a porta (padrão 8000) à internet com um túnel (ex: ngrok) para
o frontend hospedado conseguir consultar a API.

HOST (padrão 127.0.0.1, só a própria máquina) define em qual interface escutar.
Para expor na rede (túnel, VPS, Termux acessado de outro aparelho) use
HOST=0.0.0.0 e defina DASHBOARD_API_KEY no .env: sem ela, qualquer pessoa que
alcance a porta dispara buscas pagas na Groq pelo endpoint /scan.
Em VPS prefira manter 127.0.0.1 e acessar por túnel SSH
(`ssh -L 8000:127.0.0.1:8000 usuario@servidor`).
"""
import os

import uvicorn

if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("src.api.app:app", host=host, port=port, reload=False)
