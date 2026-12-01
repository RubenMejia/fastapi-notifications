import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

# import settings. A missing variable stops the server at import time before it accepts any request.
from app.core.config import settings
from app.core.errors import EmailAlreadyRegisteredError, InvalidCredentialsError
from app.db.session import engine
from app.routers import auth, health, notifications

# prints next to the server's own startup lines.
# that means we can see the logs in the terminal where the server is running.useful for debugging.
logger = logging.getLogger("uvicorn.error")


# this decorator makes the function a context manager that can be used with async with.
# It is the same as @app.on_event("startup") and @app.on_event("shutdown") but it is more modern.
@asynccontextmanager

# lifespan is a context manager that is used to start and stop the application.
# replaces the old startup and shutdown events.
# Code before yield runs once at startup and code after it at shutdown,
# like IHostedService.StartAsync / StopAsync in classic ASP.NET.
async def lifespan(app: FastAPI):
    # startup:  NOT-02 adds the DB engine, NOT-09 builds the sender registry
    logger.info("Starting Notifications API in %s mode", settings.app_env)

    # this is the code that will be executed when the application starts,
    # yield is a keyword that is used to return a value from a generator function.
    # example: def my_generator(): yield 1; yield 2; yield 3;
    # my_generator() will return a generator object that can be used to iterate over values 1, 2, 3.
    yield
    # shutdown: close whatever startup opened
    await engine.dispose()  # close every pooled connection
    logger.info("Database connections closed")


app = FastAPI(
    title="Notifications API",
    version="0.1.0",
    description="Notifications for authenticated users, sent by email, SMS or push.",
    lifespan=lifespan,
)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(notifications.router)


@app.exception_handler(EmailAlreadyRegisteredError)
async def email_already_registered_handler(
    request: Request,
    exc: EmailAlreadyRegisteredError,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": "Email already registered"},
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    # FastAPI's default 422 echoes every rejected value in "input", which would send a password
    # back to the client (and to any proxy or log that records responses). Drop only "input":
    # type, loc, msg and ctx still tell the client what to fix.
    errors = [
        {key: value for key, value in error.items() if key != "input"} for error in exc.errors()
    ]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": jsonable_encoder(errors)},
    )


@app.exception_handler(InvalidCredentialsError)
async def invalid_credentials_handler(
    request: Request,
    exc: InvalidCredentialsError,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={"detail": "Invalid email or password"},
        headers={"WWW-Authenticate": "Bearer"},
    )
