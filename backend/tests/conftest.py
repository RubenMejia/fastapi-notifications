import os

from app.models import User

# before any app import: settings must read .env.test. if not set, database will refuse to connect.
os.environ["APP_ENV"] = "test"

from collections.abc import AsyncIterator

import pytest
from alembic import command
from alembic.config import Config
from httpx import ASGITransport, AsyncClient
from sqlalchemy import make_url, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import BACKEND_DIR, settings
from app.db.base import Base
from app.db.session import get_db, get_session_factory
from app.main import app
from tests.factories import auth_headers_for, create_user

# Safety guard: never run tests against a database whose name does not end in _test.
TEST_DB_NAME = make_url(settings.database_url).database or ""
if not TEST_DB_NAME.endswith("_test"):
    raise RuntimeError(f"Refusing to run tests against database {TEST_DB_NAME!r}")


@pytest.fixture(scope="session", autouse=True)
def run_migrations() -> None:
    """Bring the test database to the latest migration, once per test run."""
    config = Config()  # without alembic.ini: skips its logging setup.
    config.set_main_option("script_location", str(BACKEND_DIR / "migrations"))
    command.upgrade(config, "head")


test_engine = create_async_engine(settings.database_url, poolclass=NullPool)
testSessionLocal = async_sessionmaker(test_engine, expire_on_commit=False)


@pytest.fixture(autouse=True)
async def clean_db() -> None:
    """Every test starts with empty tables."""
    tables = ", ".join(f'"{table.name}"' for table in Base.metadata.sorted_tables)
    if tables:
        async with test_engine.begin() as conn:
            await conn.execute(text(f"truncate {tables} RESTART IDENTITY CASCADE"))


@pytest.fixture
async def db() -> AsyncIterator[AsyncSession]:
    """A session on the test database, for arranging data and checking results."""
    async with testSessionLocal() as session:
        yield session


@pytest.fixture
async def client(db: AsyncSession) -> AsyncIterator[AsyncClient]:
    """Calls the app in-process, its database dependencies point to the test database."""
    # lambda hands back the test's own session. So the test sees exactly what the endpoint wrote.
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_session_factory] = lambda: testSessionLocal
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
async def user(db: AsyncSession) -> User:
    """A registered user: ana@example.com, password TEST_PASSWORD."""
    return await create_user(db, "ana@example.com")


@pytest.fixture
async def other_user(db: AsyncSession) -> User:
    """A second user, for ownership tests from NOT-06 on."""
    return await create_user(db, "bob@example.com")


@pytest.fixture
def auth_headers(user: User) -> dict[str, str]:
    return auth_headers_for(user)


@pytest.fixture
def other_auth_headers(other_user: User) -> dict[str, str]:
    return auth_headers_for(other_user)
