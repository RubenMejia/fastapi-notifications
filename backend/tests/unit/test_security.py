from datetime import timedelta

import jwt
import pytest

from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_hash_is_not_the_password() -> None:
    hashed = hash_password("S3cret-pass")

    assert hashed != "S3cret-pass"
    assert hashed.startswith("$argon2id$")


def test_verify_accepts_the_right_password_only() -> None:
    hashed = hash_password("S3cret-pass")

    assert verify_password("S3cret-pass", hashed)
    assert not verify_password("wrong-pass", hashed)


def test_same_password_gives_different_hashes() -> None:
    assert hash_password("S3cret-pass") != hash_password("S3cret-pass")


def test_token_round_trip_returns_the_user_id() -> None:
    assert decode_access_token(create_access_token(42)) == 42


def test_expired_token_is_rejected() -> None:
    token = create_access_token(42, expires_in=timedelta(seconds=-1))

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)


def test_tampered_token_is_rejected() -> None:
    header, _, signature = create_access_token(42).split(".")
    _, forged_payload, _ = create_access_token(1).split(".")  # claims "I am user 1"

    with pytest.raises(jwt.InvalidSignatureError):
        decode_access_token(f"{header}.{forged_payload}.{signature}")
