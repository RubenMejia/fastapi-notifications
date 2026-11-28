from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from app.core.config import settings

# Argon2id with the library's recommended settings. The salt is random and stored inside the hash.
password_hash = PasswordHash.recommended()

DUMMY_HASH = password_hash.hash("not-a-real-password")

ALGORITHM = "HS256"


def hash_password(raw: str) -> str:
    return password_hash.hash(raw)


def verify_password(raw: str, hashed: str) -> bool:
    return password_hash.verify(raw, hashed)


def create_access_token(user_id: int, expires_in: timedelta | None = None) -> str:
    expires_at = datetime.now(UTC) + (expires_in or timedelta(minutes=settings.jwt_expire_minutes))
    claims = {
        "sub": str(user_id),  # subject is the user id
        "exp": expires_at,  # expiration time
    }  # PyJWT require "sub" (subject) to be a string and "exp" (expiration time) to be datetime obj
    return jwt.encode(claims, settings.jwt_secret, algorithm=ALGORITHM)


def decode_access_token(token: str) -> int:
    """Return the user id. Raises jwt.InvalidTokenError if expired, tampered or malformed."""
    claims = jwt.decode(
        token,
        settings.jwt_secret,
        algorithms=[ALGORITHM],  # never trust the token's own "alg" header
        options={"require": ["sub", "exp"]},
    )
    return int(claims["sub"])
