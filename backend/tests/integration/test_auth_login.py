from httpx import AsyncClient

from app.core.security import decode_access_token
from app.models.user import User
from tests.factories import TEST_PASSWORD

LOGIN_URL = "/api/auth/login"


async def test_login_returns_token(client: AsyncClient, user: User) -> None:
    response = await client.post(
        LOGIN_URL, data={"username": "ana@example.com", "password": TEST_PASSWORD}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert decode_access_token(body["access_token"]) == user.id


async def test_login_wrong_password_returns_401(client: AsyncClient, user: User) -> None:
    response = await client.post(
        LOGIN_URL, data={"username": "ana@example.com", "password": "wrong-pass"}
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid email or password"}


async def test_login_unknown_email_returns_same_401(client: AsyncClient) -> None:
    response = await client.post(
        LOGIN_URL, data={"username": "nobody@example.com", "password": TEST_PASSWORD}
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid email or password"}
