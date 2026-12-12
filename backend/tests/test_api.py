
from fastapi.testclient import TestClient

from backend.app.main import app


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
        "service": "NEXORA AI API"
    }


def test_valid_analysis_request():
    payload = {
        "organization_name": "Nexora Technologies",
        "industry": "Technology",
        "analysis_goal": "Analyse sales performance and predict future revenue."
    }

    response = client.post("/api/v1/analyze", json=payload)

    assert response.status_code == 200
    assert response.json()["success"] is True


def test_invalid_analysis_request():
    payload = {
        "organization_name": "A",
        "industry": "Technology",
        "analysis_goal": "Sales"
    }

    response = client.post("/api/v1/analyze", json=payload)

    assert response.status_code == 422

from fastapi import FastAPI, HTTPException

from backend.app.core.exceptions import (
    general_exception_handler,
    http_exception_handler,
)

def test_http_exception_handler():
    test_app = FastAPI()
    test_app.add_exception_handler(
        HTTPException,
        http_exception_handler
    )

    @test_app.get("/test-error")
    async def test_error():
        raise HTTPException(
            status_code=404,
            detail="Resource not found"
        )

    test_client = TestClient(test_app)

    response = test_client.get("/test-error")

    assert response.status_code == 404
    assert response.json() == {
        "success": False,
        "error": {
            "message": "Resource not found",
            "status_code": 404
        }
    }


def test_general_exception_handler():
    test_app = FastAPI()
    test_app.add_exception_handler(
        Exception,
        general_exception_handler
    )

    @test_app.get("/test-server-error")
    async def test_server_error():
        raise RuntimeError("Internal test error")

    test_client = TestClient(
        test_app,
        raise_server_exceptions=False
    )

    response = test_client.get("/test-server-error")

    assert response.status_code == 500
    assert response.json() == {
        "success": False,
        "error": {
            "message": "An unexpected server error occurred.",
            "status_code": 500
        }
    }

def test_database_health_endpoint():
    response = client.get("/api/v1/health/database")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "database": "connected"
    }