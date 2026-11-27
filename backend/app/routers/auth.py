from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from app.core.deps import CurrentUser
from app.db.session import DbSession
from app.repositories.user_repository import UserRepository
from app.schemas.token import Token
from app.schemas.user import UserCreate, UserResponse
from app.services.auth_service import AuthService

LoginForm = Annotated[OAuth2PasswordRequestForm, Depends()]

router = APIRouter(
    prefix="/api/auth",
    tags=["auth"],
    responses={status.HTTP_401_UNAUTHORIZED: {"description": "Invalid emial or password"}},
)


# Dependency injection function, like a constructor
def get_auth_service(db: DbSession) -> AuthService:
    return AuthService(UserRepository(db))


AuthServiceDependency = Annotated[AuthService, Depends(get_auth_service)]


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    responses={status.HTTP_409_CONFLICT: {"description": "Email already registered"}},
)
async def register(data: UserCreate, service: AuthServiceDependency) -> UserResponse:
    user = await service.register(data)
    return UserResponse.model_validate(user)


@router.post(
    "/login",
    responses={status.HTTP_401_UNAUTHORIZED: {"description": "Invalid email or password"}},
)
async def login(form: LoginForm, service: AuthServiceDependency) -> Token:
    access_token = await service.login(form.username, form.password)
    return Token(access_token=access_token)


@router.get(
    "/me", responses={status.HTTP_401_UNAUTHORIZED: {"description": "Invalid or expired token"}}
)
async def me(current_user: CurrentUser) -> UserResponse:
    return UserResponse.model_validate(current_user)
