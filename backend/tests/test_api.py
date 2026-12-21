
from unittest.mock import MagicMock, patch

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.db.session import get_db
from backend.app.core.dependencies import get_current_user
from backend.app.core.exceptions import (
    general_exception_handler,
    http_exception_handler,
)


client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_endpoint():
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "NEXORA AI API",
    }


def test_valid_analysis_request():
    payload = {
        "organization_name": "Nexora Technologies",
        "industry": "Technology",
        "analysis_goal": "Analyse sales performance and predict future revenue.",
    }

    app.dependency_overrides[get_current_user] = (
        lambda: MagicMock()
    )

    try:
        response = client.post("/api/v1/analyze", json=payload)

        assert response.status_code == 200
        assert response.json()["success"] is True

    finally:
        app.dependency_overrides.clear()


def test_invalid_analysis_request():
    payload = {
        "organization_name": "A",
        "industry": "Technology",
        "analysis_goal": "Sales",
    }

    app.dependency_overrides[get_current_user] = (
        lambda: MagicMock()
    )

    try:
        response = client.post("/api/v1/analyze", json=payload)

        assert response.status_code == 422

    finally:
        app.dependency_overrides.clear()


def test_analysis_requires_authentication():
    payload = {
        "organization_name": "Nexora Technologies",
        "industry": "Technology",
        "analysis_goal": "Analyse sales performance.",
    }

    response = client.post("/api/v1/analyze", json=payload)

    assert response.status_code == 401


def test_http_exception_handler():
    test_app = FastAPI()
    test_app.add_exception_handler(
        HTTPException,
        http_exception_handler,
    )

    @test_app.get("/test-error")
    async def test_error():
        raise HTTPException(
            status_code=404,
            detail="Resource not found",
        )

    test_client = TestClient(test_app)

    response = test_client.get("/test-error")

    assert response.status_code == 404
    assert response.json() == {
        "success": False,
        "error": {
            "message": "Resource not found",
            "status_code": 404,
        },
    }


def test_general_exception_handler():
    test_app = FastAPI()
    test_app.add_exception_handler(
        Exception,
        general_exception_handler,
    )

    @test_app.get("/test-server-error")
    async def test_server_error():
        raise RuntimeError("Internal test error")

    test_client = TestClient(
        test_app,
        raise_server_exceptions=False,
    )

    response = test_client.get("/test-server-error")

    assert response.status_code == 500
    assert response.json() == {
        "success": False,
        "error": {
            "message": "An unexpected server error occurred.",
            "status_code": 500,
        },
    }


def test_database_health_endpoint():
    response = client.get("/api/v1/health/database")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "database": "connected",
    }


def test_registration_duplicate_email_returns_409():
    payload = {
        "full_name": "Test User",
        "email": "test@example.com",
        "password": "NexoraTest@123",
        "organization_name": "Test Organization",
        "industry": "Technology",
    }

    app.dependency_overrides[get_db] = lambda: iter([MagicMock()])

    try:
        with patch(
            "backend.app.api.v1.auth.register_user",
            side_effect=ValueError(
                "An account with this email already exists."
            ),
        ):
            response = client.post(
                "/api/v1/auth/register",
                json=payload,
            )

        assert response.status_code == 409
        assert response.json()["success"] is False
        assert response.json()["error"]["status_code"] == 409
        assert response.json()["error"]["message"] == (
            "An account with this email already exists."
        )

    finally:
        app.dependency_overrides.clear()