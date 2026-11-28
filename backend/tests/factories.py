"""Test data builders shared by conftest fixtures and tests."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, hash_password
from app.models.user import User
from app.repositories.user_repository import UserRepository

TEST_PASSWORD = "S3cret-pass"
TEST_PASSWORD_HASH = hash_password(TEST_PASSWORD)  # hashed once per run: Argon2 is slow on purpose


async def create_user(db: AsyncSession, email: str) -> User:
    return await UserRepository(db).add(User(email=email, hashed_password=TEST_PASSWORD_HASH))


def auth_headers_for(user: User) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}
