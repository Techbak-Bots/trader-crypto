"""App FastAPI que serve o dashboard: inicia o scheduler do radar de notícias
no startup, expõe os endpoints REST e, se existir um build do frontend
(`frontend/dist/`), serve ele também — assim um único processo (`server.py`)
cobre backend + frontend, sem precisar de Node/Nginx separado (útil pra rodar
em ambientes com poucos recursos, ex: Termux num celular).
"""
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .. import scheduler
from ..config import load_news_config
from .auth import api_key_configured
from .routers.markets import router as markets_router

log = logging.getLogger("api")



@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Sobe o scheduler no início do app e o desliga ao encerrar (substitui os
    antigos `@app.on_event`, obsoletos no FastAPI). Só roda quando o servidor
    inicia de verdade; `TestClient` sem `with` não dispara."""
    if not api_key_configured():
        log.warning(
            "DASHBOARD_API_KEY não definida: POST /api/markets/*/scan está aberto a quem "
            "alcançar a porta. Defina a variável no .env se expuser o servidor na rede."
        )
    cfg = load_news_config()
    scheduler.start(cfg)
    try:
        yield
    finally:
        scheduler.stop()


app = FastAPI(title="Trader Crypto — Dashboard API", lifespan=lifespan)

_allowed_origins = [
    origin.strip()
    for origin in os.environ.get("DASHBOARD_ALLOWED_ORIGINS", "http://localhost:5173").split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],  # inclui X-API-Key
)

app.include_router(markets_router)


_frontend_dist = Path(__file__).resolve().parent.parent.parent / "frontend" / "dist"
if _frontend_dist.is_dir():
    app.mount("/", StaticFiles(directory=str(_frontend_dist), html=True), name="frontend")
