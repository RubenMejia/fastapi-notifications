# Notifications API

Notification management for authenticated users, sent by email, SMS or push notification.
Built with Python and FastAPI as a take-home challenge.

## Features
- Register with email and password (`POST /api/auth/register`)
- Log in with email and password and get a 30-minute JWT (`POST /api/auth/login`)
- See who you are logged in as (`GET /api/auth/me`); Swagger's **Authorize** button logs in from `/docs`
- Create a notification with a title, content, channel (email, SMS or push) and recipient (`POST /api/notifications`); it belongs to the logged-in user and starts as `pending`

_More as features land (NOT-05 to NOT-11)._

## How to run
**Prerequisites (local development):** Python 3.13, [uv](https://docs.astral.sh/uv/) and Docker.

    docker compose up -d db          # PostgreSQL 16 on localhost:5432
    cd backend
    cp .env.example .env             # PowerShell: Copy-Item .env.example .env; then set JWT_SECRET
    uv sync
    uv run alembic upgrade head
    uv run fastapi dev app/main.py

Then open http://127.0.0.1:8000/docs. A Docker-only setup arrives in NOT-12.

## How to run the tests

Tests run against a separate, throwaway Postgres (`notifications_test` on port 5433, kept in memory):

    docker compose -f docker-compose.test.yml up -d db_test
    cd backend
    uv run pytest

Migrations are applied at the start of the run and coverage is printed at the end.
Stop the test database with `docker compose -f docker-compose.test.yml down`.

## Environment variables
All variables are listed in `backend/.env.example`.
`JWT_SECRET` must be at least 32 characters; the app refuses to start otherwise. Generate one with
`uv run python -c "import secrets; print(secrets.token_urlsafe(32))"`.

## Routes
Interactive documentation: `/docs` (Swagger UI) and `/redoc`.

## Decisions made
- **uv for dependencies:** one tool for the Python version, the virtual environment and a lockfile.
- **Typed settings that fail fast:** missing configuration stops the app at startup instead of failing later.
- **Pre-commit with the project's own Ruff:** the same linter version locally and in CI.
- **PostgreSQL in Docker for local development:** one command gives every developer the same database version.
- **Alembic migrations from the first table:** versioned, reversible schema changes instead of `create_all`, with a naming convention that gives every constraint a predictable name.
- **Separate test database (`notifications_test`, port 5433, in memory):** tests can never touch dev data. A guard in `tests/conftest.py` refuses any database whose name does not end in `_test`. Migrations run once per test session and every table is emptied before each test, so tests are independent and run in any order.
- **Argon2 password hashing (pwdlib), off the event loop:** passwords are stored only as Argon2id hashes. Hashing runs in a worker thread, so one registration never stalls other requests.
- **Emails stored lowercase:** uniqueness is case-insensitive, so `Ana@Example.com` and `ana@example.com` are the same account.
- **Domain errors mapped to HTTP in one place:** services raise `EmailAlreadyRegisteredError` and `main.py` maps it to 409. The unique constraint backs the service's pre-check, so two simultaneous registrations still get a 409, never a 500.
- **Strict input:** unknown fields are rejected with 422, and passwords must be 8 to 128 characters.
- **422 responses never echo what was sent:** FastAPI's default validation error repeats each rejected value, which would return a password to the client. A handler in `main.py` keeps the error's type, location and message and drops the value.
- **JWT access tokens (HS256, 30 minutes, `sub` = user id):** stateless authentication. On every request `get_current_user` checks the signature, the expiry and that the user still exists.
- **One 401 for every bad credential, in the same time:** an unknown email is verified against a dummy hash, so neither the message nor the response time reveals which emails have accounts.
- **A JWT secret of at least 32 bytes:** `Settings` refuses a shorter one, as RFC 7518 asks for HS256.
- **Test users are created directly, not through the API:** fixtures insert a user with a pre-computed hash and mint its token, so each test skips two Argon2 runs. Login has its own endpoint tests.
- **Owner from the token, never from the body:** `NotificationCreate` has no `owner_id` and rejects unknown fields, so a client cannot create a notification for someone else.
- **Integrity in the database too:** `owner_id` is a foreign key with `ON DELETE CASCADE` and an index, and `status` has a server default plus a `CHECK` constraint for its three values.
- **Channel as a plain string column:** no database enum, so adding a channel needs no migration. For now the API accepts the three channels with a `Literal`; the sender registry replaces it in NOT-09.
- **Inputs stripped and limited to the column sizes:** title 1–120 characters, content 1–2000, recipient up to 255, so the API answers 422 before the database could fail with a 500.

## Areas to improve
- A readiness check that also pings the database; today `/health` only proves the process is up.
- Case-insensitive uniqueness is enforced by the API, which lowercases emails. A unique index on `lower(email)`, or a `CITEXT` column, would also cover writes that bypass the API.
- Registration reveals whether an email already exists (409). That is fine for this challenge; a production sign-up could answer the same way in both cases and confirm by email.
- No refresh tokens or server-side logout: a stolen token works until it expires (30 minutes). Production would pair short access tokens with rotating refresh tokens, or keep a denylist of revoked token ids for logout.
- No rate limiting on login: Argon2 slows each guess, but a limit per IP and per account would stop online brute force.

## Technologies
Python 3.13 · FastAPI · SQLAlchemy 2.0 (async) · Alembic · PostgreSQL 16 · Docker · pydantic-settings · Ruff · pre-commit · pwdlib (Argon2)

## Author
Ruben · [LinkedIn](https://www.linkedin.com/in/rubenmejia77/) · [GitHub](https://github.com/RubenMejia)