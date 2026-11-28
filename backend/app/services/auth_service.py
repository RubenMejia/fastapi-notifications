import asyncio

from app.core.errors import EmailAlreadyRegisteredError, InvalidCredentialsError
from app.core.security import DUMMY_HASH, create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate


class AuthService:
    def __init__(self, users: UserRepository) -> None:
        self.users = users

    async def register(self, data: UserCreate) -> User:
        if await self.users.get_by_email(data.email) is not None:
            raise EmailAlreadyRegisteredError(data.email)

        # Argon2 takes -0.1s of CPU on purpose to slow down brute force attacks
        # a worker thread keeps the event loop free

        hashed = await asyncio.to_thread(hash_password, data.password)
        return await self.users.add(User(email=data.email, hashed_password=hashed))

    async def login(self, email: str, password: str) -> str:
        user = await self.users.get_by_email(email.strip().lower())
        # Verify even for an unknown email, so both failures take the same ~0.1 s.
        hashed = user.hashed_password if user else DUMMY_HASH
        valid = await asyncio.to_thread(verify_password, password, hashed)
        if user is None or not valid:
            raise InvalidCredentialsError()
        return create_access_token(user.id)
