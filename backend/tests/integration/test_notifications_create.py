from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notification import Notification
from app.models.user import User

URL = "/api/notifications"
VALID = {
    "title": "Welcome",
    "content": "Hi Ana, your account is ready.",
    "channel": "email",
    "recipient": "ana@example.com",
}


async def test_create_returns_201_pending(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    response = await client.post(URL, json=VALID, headers=auth_headers)
    assert response.status_code == 201
    body = response.json()
    assert {key: body[key] for key in VALID} == VALID
    assert body["status"] == "pending"
    assert body["sent_at"] is None
    assert set(body) == {*VALID, "id", "status", "sent_at", "created_at", "updated_at"}


async def test_create_requires_auth(client: AsyncClient) -> None:
    response = await client.post(URL, json=VALID)

    assert response.status_code == 401  # Unauthorized


async def test_create_owner_comes_from_token(
    client: AsyncClient,
    db: AsyncSession,
    user: User,
    other_user: User,
    other_auth_headers: dict[str, str],
) -> None:
    response = await client.post(URL, json=VALID, headers=other_auth_headers)

    notification = await db.get(Notification, response.json()["id"])
    assert notification is not None
    assert notification.owner_id == other_user.id


async def test_create_unknown_channel_returns_422(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    response = await client.post(URL, json={**VALID, "channel": "fax"}, headers=auth_headers)

    assert response.status_code == 422


async def test_create_title_too_long_returns_422(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    response = await client.post(URL, json={**VALID, "title": "x" * 121}, headers=auth_headers)

    assert response.status_code == 422


async def test_create_blank_title_returns_422(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    response = await client.post(URL, json={**VALID, "title": "   "}, headers=auth_headers)

    assert response.status_code == 422


async def test_create_rejects_owner_id_in_body(
    client: AsyncClient, other_user: User, auth_headers: dict[str, str]
) -> None:
    response = await client.post(
        URL, json={**VALID, "owner_id": other_user.id}, headers=auth_headers
    )

    assert response.status_code == 422


async def test_create_strips_title(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    response = await client.post(URL, json={**VALID, "title": "   Hello   "}, headers=auth_headers)

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Hello"
