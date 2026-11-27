from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from app.core.security import decode_access_token
from app.db.session import DbSession
from app.models.user import User
from app.repositories.user_repository import UserRepository

# Reads "Authorization: Bearer <token>" and tells Swagger where the Authorize button logs in.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: DbSession) -> User:

    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        user_id = decode_access_token(token)
    except (jwt.InvalidTokenError, ValueError) as exc:
        raise unauthorized from exc

    user = await UserRepository(db).get_by_id(user_id)
    if user is None:  # a valid token for a user that no longer exists
        raise unauthorized
    return user


# Shorthand for any protected route: `current_user: CurrentUser`.
CurrentUser = Annotated[User, Depends(get_current_user)]
