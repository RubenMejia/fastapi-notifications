from datetime import timedelta

import jwt
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token
from app.models.user import User

ME_URL = "/api/auth/me"


async def test_me_returns_current_user(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    response = await client.get(ME_URL, headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["email"] == "ana@example.com"


async def test_me_without_token_returns_401(client: AsyncClient) -> None:
    response = await client.get(ME_URL)

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


async def test_me_with_invalid_token_returns_401(client: AsyncClient, user: User) -> None:
    forged = jwt.encode({"sub": str(user.id), "exp": 9999999999}, "x" * 32, algorithm="HS256")

    response = await client.get(ME_URL, headers={"Authorization": f"Bearer {forged}"})

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


async def test_me_with_expired_token_returns_401(client: AsyncClient, user: User) -> None:
    expired = create_access_token(user.id, expires_in=timedelta(minutes=-1))

    response = await client.get(ME_URL, headers={"Authorization": f"Bearer {expired}"})

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


async def test_me_with_token_of_deleted_user_returns_401(
    client: AsyncClient, db: AsyncSession, user: User, auth_headers: dict[str, str]
) -> None:
    await db.delete(user)
    await db.commit()

    response = await client.get(ME_URL, headers=auth_headers)

    assert response.status_code == 401
