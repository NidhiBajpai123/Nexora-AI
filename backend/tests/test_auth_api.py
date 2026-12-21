
from unittest.mock import MagicMock, patch
from uuid import uuid4

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.db.session import get_db


client = TestClient(app)


def test_login_success():
    user = MagicMock()
    user.id = uuid4()
    user.full_name = "Test User"
    user.email = "test@example.com"

    payload = {
        "email": "test@example.com",
        "password": "NexoraTest@123",
    }

    app.dependency_overrides[get_db] = lambda: iter([MagicMock()])

    try:
        with patch(
            "backend.app.api.v1.auth.login_user",
            return_value=(user, "test-access-token"),
        ):
            response = client.post(
                "/api/v1/auth/login",
                json=payload,
            )

        assert response.status_code == 200
        assert response.json()["access_token"] == "test-access-token"
        assert response.json()["token_type"] == "bearer"
        assert response.json()["email"] == "test@example.com"

    finally:
        app.dependency_overrides.clear()


def test_login_invalid_credentials():
    payload = {
        "email": "test@example.com",
        "password": "WrongPassword123",
    }

    app.dependency_overrides[get_db] = lambda: iter([MagicMock()])

    try:
        with patch(
            "backend.app.api.v1.auth.login_user",
            side_effect=ValueError("Invalid email or password."),
        ):
            response = client.post(
                "/api/v1/auth/login",
                json=payload,
            )

        assert response.status_code == 401
        assert response.json()["error"]["status_code"] == 401
        assert response.json()["error"]["message"] == (
            "Invalid email or password."
        )

    finally:
        app.dependency_overrides.clear()


def test_login_inactive_account():
    payload = {
        "email": "test@example.com",
        "password": "NexoraTest@123",
    }

    app.dependency_overrides[get_db] = lambda: iter([MagicMock()])

    try:
        with patch(
            "backend.app.api.v1.auth.login_user",
            side_effect=ValueError("This account is inactive."),
        ):
            response = client.post(
                "/api/v1/auth/login",
                json=payload,
            )

        assert response.status_code == 401
        assert response.json()["error"]["status_code"] == 401
        assert response.json()["error"]["message"] == (
            "This account is inactive."
        )

    finally:
        app.dependency_overrides.clear()


def test_login_invalid_request():
    payload = {
        "email": "not-an-email",
        "password": "",
    }

    response = client.post(
        "/api/v1/auth/login",
        json=payload,
    )

    assert response.status_code == 422