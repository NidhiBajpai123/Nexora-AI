from datetime import timedelta
from unittest.mock import MagicMock
from uuid import uuid4

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from backend.app.core.dependencies import get_current_user
from backend.app.core.tokens import create_access_token
from backend.app.db.session import get_db
from backend.app.models.user import User


app = FastAPI()


@app.get("/protected")
def protected_route(
    current_user: User = Depends(get_current_user),
):
    return {"user_id": str(current_user.id)}


def test_missing_token_returns_401():
    client = TestClient(app)

    response = client.get("/protected")

    assert response.status_code == 401
    assert response.json()["detail"] == (
        "Authentication credentials were not provided."
    )


def test_invalid_token_returns_401():
    client = TestClient(app)

    response = client.get(
        "/protected",
        headers={"Authorization": "Bearer invalid.token.value"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == (
        "Invalid or expired access token."
    )


def test_expired_token_returns_401():
    token = create_access_token(
        str(uuid4()),
        expires_delta=timedelta(seconds=-1),
    )

    client = TestClient(app)

    response = client.get(
        "/protected",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == (
        "Invalid or expired access token."
    )


def test_valid_token_with_nonexistent_user_returns_401():
    token = create_access_token(str(uuid4()))

    mock_db = MagicMock()
    mock_db.query.return_value.filter.return_value.first.return_value = None

    app.dependency_overrides[get_db] = lambda: mock_db

    try:
        client = TestClient(app)

        response = client.get(
            "/protected",
            headers={"Authorization": f"Bearer {token}"},
        )

        assert response.status_code == 401
        assert response.json()["detail"] == "User is not authorized."

    finally:
        app.dependency_overrides.clear()


def test_inactive_user_returns_401():
    user_id = uuid4()
    token = create_access_token(str(user_id))

    mock_user = MagicMock()
    mock_user.id = user_id
    mock_user.is_active = False

    mock_db = MagicMock()
    mock_db.query.return_value.filter.return_value.first.return_value = mock_user

    app.dependency_overrides[get_db] = lambda: mock_db

    try:
        client = TestClient(app)

        response = client.get(
            "/protected",
            headers={"Authorization": f"Bearer {token}"},
        )

        assert response.status_code == 401
        assert response.json()["detail"] == "User is not authorized."

    finally:
        app.dependency_overrides.clear()


def test_valid_active_user_can_access_protected_route():
    user_id = uuid4()
    token = create_access_token(str(user_id))

    mock_user = MagicMock()
    mock_user.id = user_id
    mock_user.is_active = True

    mock_db = MagicMock()
    mock_db.query.return_value.filter.return_value.first.return_value = mock_user

    app.dependency_overrides[get_db] = lambda: mock_db

    try:
        client = TestClient(app)

        response = client.get(
            "/protected",
            headers={"Authorization": f"Bearer {token}"},
        )

        assert response.status_code == 200
        assert response.json() == {"user_id": str(user_id)}

    finally:
        app.dependency_overrides.clear()