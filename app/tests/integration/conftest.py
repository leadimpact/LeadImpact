"""Integration tests run against a real Postgres: a throwaway `liu_test` database on the dev server
(`make db`), migrated with Alembic and seeded. Skipped when Postgres isn't reachable.

Override with LIU_TEST_DATABASE_URL.
"""

import asyncio
import os
import subprocess
import sys
from collections.abc import AsyncIterator, Iterator
from pathlib import Path

import asyncpg
import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

TEST_URL = os.environ.get("LIU_TEST_DATABASE_URL", "postgresql+asyncpg://liu:liu@localhost:5434/liu_test")
os.environ["LIU_DATABASE_URL"] = TEST_URL  # before core.config is first read

APP_DIR = Path(__file__).resolve().parents[2]


async def _recreate_database() -> None:
    dsn, _, name = TEST_URL.replace("+asyncpg", "").rpartition("/")
    conn = await asyncpg.connect(f"{dsn}/postgres", timeout=3)
    try:
        await conn.execute(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)')
        await conn.execute(f'CREATE DATABASE "{name}"')
    finally:
        await conn.close()


@pytest.fixture(scope="session", autouse=True)
def database() -> Iterator[None]:
    try:
        asyncio.run(_recreate_database())
    except (OSError, asyncpg.PostgresError) as exc:
        pytest.skip(f"Postgres not reachable for integration tests ({exc}); run `make db`")
    env = {**os.environ, "LIU_DATABASE_URL": TEST_URL}
    for args in (["alembic", "upgrade", "head"], ["seed"]):
        subprocess.run([sys.executable, "-m", *args], cwd=APP_DIR, env=env, check=True, capture_output=True)  # noqa: S603
    yield


@pytest.fixture
async def session() -> AsyncIterator[AsyncSession]:
    from core.db import get_sessionmaker

    async with get_sessionmaker()() as s:
        yield s
        await s.rollback()


@pytest.fixture
async def client() -> AsyncIterator[httpx.AsyncClient]:
    from main import app

    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as c:
        yield c
