
from unittest.mock import MagicMock

import pytest

from backend.app.models.enums import OrganizationRole
from backend.app.models.organization import Organization
from backend.app.models.organization_membership import OrganizationMembership
from backend.app.models.user import User
from backend.app.schemas.auth import RegisterRequest
from backend.app.services.auth_service import register_user
from sqlalchemy.exc import IntegrityError


def create_registration_request():
    return RegisterRequest(
        full_name="Test User",
        email="TEST@example.com",
        password="NexoraTest@123",
        organization_name="Test Organization",
        industry="Technology",
    )


def test_successful_registration(monkeypatch):
    db = MagicMock()

    db.query.return_value.filter.return_value.first.return_value = None

    monkeypatch.setattr(
        "backend.app.services.auth_service.hash_password",
        lambda password: "hashed-password",
    )

    request = create_registration_request()

    user, organization = register_user(db, request)

    added_objects = [
        call.args[0] for call in db.add.call_args_list
    ]

    membership = next(
        obj for obj in added_objects
        if isinstance(obj, OrganizationMembership)
    )

    assert isinstance(user, User)
    assert isinstance(organization, Organization)
    assert user.email == "test@example.com"
    assert user.password_hash == "hashed-password"
    assert organization.name == "Test Organization"
    assert membership.role == OrganizationRole.OWNER

    assert db.commit.called
    db.rollback.assert_not_called()


def test_duplicate_email_is_rejected():
    db = MagicMock()

    db.query.return_value.filter.return_value.first.return_value = User(
        full_name="Existing User",
        email="test@example.com",
        password_hash="existing-hash",
    )

    with pytest.raises(
        ValueError,
        match="An account with this email already exists.",
    ):
        register_user(db, create_registration_request())

    db.add.assert_not_called()
    db.commit.assert_not_called()


def test_registration_rolls_back_on_database_error(monkeypatch):
    db = MagicMock()

    db.query.return_value.filter.return_value.first.return_value = None
    db.flush.side_effect = RuntimeError("Database error")

    monkeypatch.setattr(
        "backend.app.services.auth_service.hash_password",
        lambda password: "hashed-password",
    )

    with pytest.raises(RuntimeError, match="Database error"):
        register_user(db, create_registration_request())

    db.rollback.assert_called_once()
    db.commit.assert_not_called()

def test_database_duplicate_email_conflict(monkeypatch):
    db = MagicMock()

    existing_user = User(
        full_name="Existing User",
        email="test@example.com",
        password_hash="existing-hash",
    )

    db.query.return_value.filter.return_value.first.side_effect = [
        None,
        existing_user,
    ]

    db.flush.side_effect = IntegrityError(
        "INSERT INTO users",
        {},
        Exception("Duplicate email"),
    )

    monkeypatch.setattr(
        "backend.app.services.auth_service.hash_password",
        lambda password: "hashed-password",
    )

    with pytest.raises(
        ValueError,
        match="An account with this email already exists.",
    ):
        register_user(db, create_registration_request())

    db.rollback.assert_called_once()
    db.commit.assert_not_called()