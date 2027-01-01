from collections.abc import AsyncGenerator
from typing import Any

from fastapi import HTTPException, status

from workout_api.configs.settings import settings

try:
    from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
    from sqlalchemy.orm import sessionmaker

    engine: Any = create_async_engine(settings.DATABASE_URL, echo=False)
    async_session: Any = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    DATABASE_DRIVER_AVAILABLE = True
except (ImportError, ModuleNotFoundError):
    AsyncSession = Any  # type: ignore[assignment,misc]
    engine = None
    async_session = None
    DATABASE_DRIVER_AVAILABLE = False


async def get_session() -> AsyncGenerator[Any, None]:
    if not DATABASE_DRIVER_AVAILABLE or async_session is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Driver assíncrono do Postgres (asyncpg/greenlet) indisponível neste ambiente.",
        )
    async with async_session() as session:
        yield session
