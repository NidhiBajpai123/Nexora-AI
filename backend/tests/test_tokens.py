from datetime import timedelta
from pydantic import SecretStr

import jwt
import pytest

from backend.app.core.tokens import create_access_token, decode_access_token
from backend.app.core.config import settings 


def test_access_token_contains_user_id():
    token = create_access_token("test-user-123")

    payload = decode_access_token(token)

    assert payload["sub"] == "test-user-123"


def test_access_token_contains_expiry():
    token = create_access_token("test-user-123")

    payload = decode_access_token(token)

    assert "exp" in payload
    assert "iat" in payload


def test_expired_token_is_rejected():
    token = create_access_token(
        "test-user-123",
        expires_delta=timedelta(seconds=-1),
    )

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)


def test_invalid_token_is_rejected():
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token("invalid.token.value")
        
def test_token_creation_fails_without_secret(monkeypatch):
    monkeypatch.setattr(settings, "jwt_secret_key", SecretStr(""))

    with pytest.raises(RuntimeError, match="JWT secret key is not configured"):
        create_access_token("test-user-123")