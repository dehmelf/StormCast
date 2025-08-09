from typing import Any, Sequence
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine, AsyncSession
from sqlalchemy import text
from sqlalchemy.orm import sessionmaker


def create_engine(database_url: str) -> AsyncEngine:
    return create_async_engine(database_url, pool_pre_ping=True, future=True)


def create_session_factory(engine: AsyncEngine) -> sessionmaker:
    return sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def execute(engine: AsyncEngine, sql: str, params: dict[str, Any] | None = None) -> None:
    async with engine.begin() as conn:
        await conn.execute(text(sql), params or {})


async def fetch_all(engine: AsyncEngine, sql: str, params: dict[str, Any] | None = None) -> Sequence[Any]:
    async with engine.connect() as conn:
        result = await conn.execute(text(sql), params or {})
        return result.fetchall()


async def fetch_one(engine: AsyncEngine, sql: str, params: dict[str, Any] | None = None) -> Any:
    async with engine.connect() as conn:
        result = await conn.execute(text(sql), params or {})
        return result.fetchone() 