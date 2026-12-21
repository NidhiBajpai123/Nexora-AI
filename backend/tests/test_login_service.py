
from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from backend.app.models.user import User
from backend.app.services.auth_service import login_user


def create_test_user(is_active=True):
    user = User(
        id=uuid4(),
        full_name="Test User",
        email="test@example.com",
        password_hash="hashed-password",
        is_active=is_active,
    )

    return user


def test_successful_login(monkeypatch):
    db = MagicMock()
    user = create_test_user()

    db.query.return_value.filter.return_value.first.return_value = user

    monkeypatch.setattr(
        "backend.app.services.auth_service.verify_password",
        lambda password, hashed: password == "NexoraTest@123"
        and hashed == "hashed-password",
    )

    monkeypatch.setattr(
        "backend.app.services.auth_service.create_access_token",
        lambda subject: "test-access-token",
    )

    returned_user, access_token = login_user(
        db,
        "TEST@example.com",
        "NexoraTest@123",
    )

    assert returned_user == user
    assert access_token == "test-access-token"


def test_login_with_unknown_email():
    db = MagicMock()

    db.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(ValueError, match="Invalid email or password."):
        login_user(db, "unknown@example.com", "NexoraTest@123")


def test_login_with_incorrect_password(monkeypatch):
    db = MagicMock()
    user = create_test_user()

    db.query.return_value.filter.return_value.first.return_value = user

    monkeypatch.setattr(
        "backend.app.services.auth_service.verify_password",
        lambda password, hashed: False,
    )

    with pytest.raises(ValueError, match="Invalid email or password."):
        login_user(db, "test@example.com", "WrongPassword123")


def test_login_with_inactive_account(monkeypatch):
    db = MagicMock()
    user = create_test_user(is_active=False)

    db.query.return_value.filter.return_value.first.return_value = user

    monkeypatch.setattr(
        "backend.app.services.auth_service.verify_password",
        lambda password, hashed: True,
    )

    with pytest.raises(ValueError, match="This account is inactive."):
        login_user(db, "test@example.com", "NexoraTest@123")
