import asyncio
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi_pagination import add_pagination
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from workout_api.configs.database import DATABASE_DRIVER_AVAILABLE, engine
from workout_api.contrib.models import BaseModel
from workout_api.routers import api_router

logger = logging.getLogger("workout_api")
STATIC_DIR = Path(__file__).resolve().parent / "static"


async def create_tables() -> bool:
    """Tenta inicializar as tabelas no Postgres sem impedir o boot da API."""
    if not DATABASE_DRIVER_AVAILABLE or engine is None:
        logger.warning(
            "Driver Postgres indisponível. "
            "App gerador de treinos em / e /treinos/* segue disponível."
        )
        return False
    try:
        async with asyncio.timeout(2.0):
            async with engine.begin() as conn:
                await conn.run_sync(BaseModel.metadata.create_all)
        logger.info("Tabelas verificadas/criadas no Postgres.")
        return True
    except (OSError, SQLAlchemyError, TimeoutError) as exc:
        logger.warning(
            "Postgres indisponível no startup (%s). "
            "App gerador de treinos em / e /treinos/* segue disponível.",
            type(exc).__name__,
        )
        return False


async def check_database() -> str:
    """Verifica conectividade rápida com o Postgres para o endpoint /health."""
    if not DATABASE_DRIVER_AVAILABLE or engine is None:
        return "offline"
    try:
        async with asyncio.timeout(1.5):
            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
        return "connected"
    except (OSError, SQLAlchemyError, TimeoutError):
        return "offline"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    await create_tables()
    yield
    if engine is not None:
        await engine.dispose()


app = FastAPI(
    title="WorkoutApi",
    description=(
        "API assíncrona para gestão de atletas, categorias e centros de treinamento "
        "+ Gerador Inteligente de Treinos com interface web integrada."
    ),
    version="2.0.0",
    lifespan=lifespan,
)


@app.get("/health", tags=["infra"], summary="Status da API e do Postgres")
async def health():
    db_status = await check_database()
    return {
        "status": "ok",
        "api": "online",
        "database": db_status,
        "version": app.version,
    }


@app.get("/", include_in_schema=False)
async def web_app():
    return FileResponse(STATIC_DIR / "index.html")


app.include_router(api_router)
add_pagination(app)

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
