from unittest.mock import MagicMock
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException
from fastapi.testclient import TestClient

from backend.app.core.dependencies import get_current_user
from backend.app.core.permissions import (
    get_current_membership,
    require_roles,
)
from backend.app.db.session import get_db
from backend.app.models.enums import OrganizationRole


app = FastAPI()


@app.get("/organizations/{organization_id}/membership")
def membership_route(
    membership=Depends(get_current_membership),
):
    return {
        "organization_id": str(membership.organization_id),
        "user_id": str(membership.user_id),
    }


@app.get("/organizations/{organization_id}/admin")
def admin_route(
    membership=Depends(
        require_roles(
            OrganizationRole.OWNER,
            OrganizationRole.ADMIN,
        )
    ),
):
    return {"message": "Admin access granted."}


def configure_dependencies(membership):
    mock_user = MagicMock()
    mock_user.id = uuid4()

    mock_db = MagicMock()
    mock_db.query.return_value.filter.return_value.first.return_value = (
        membership
    )

    app.dependency_overrides[get_current_user] = lambda: mock_user
    app.dependency_overrides[get_db] = lambda: mock_db

    return mock_user


def test_organization_member_can_access_membership():
    organization_id = uuid4()
    mock_membership = MagicMock()
    mock_membership.organization_id = organization_id
    mock_membership.user_id = uuid4()

    configure_dependencies(mock_membership)

    try:
        client = TestClient(app)

        response = client.get(
            f"/organizations/{organization_id}/membership"
        )

        assert response.status_code == 200
        assert response.json()["organization_id"] == str(organization_id)

    finally:
        app.dependency_overrides.clear()


def test_non_member_cannot_access_organization():
    organization_id = uuid4()

    configure_dependencies(None)

    try:
        client = TestClient(app)

        response = client.get(
            f"/organizations/{organization_id}/membership"
        )

        assert response.status_code == 403
        assert response.json()["detail"] == (
            "You do not have access to this organization."
        )

    finally:
        app.dependency_overrides.clear()


def test_admin_can_access_admin_route():
    organization_id = uuid4()

    mock_membership = MagicMock()
    mock_membership.organization_id = organization_id
    mock_membership.role = OrganizationRole.ADMIN

    configure_dependencies(mock_membership)

    try:
        client = TestClient(app)

        response = client.get(
            f"/organizations/{organization_id}/admin"
        )

        assert response.status_code == 200
        assert response.json()["message"] == "Admin access granted."

    finally:
        app.dependency_overrides.clear()


def test_viewer_cannot_access_admin_route():
    organization_id = uuid4()

    mock_membership = MagicMock()
    mock_membership.organization_id = organization_id
    mock_membership.role = OrganizationRole.VIEWER

    configure_dependencies(mock_membership)

    try:
        client = TestClient(app)

        response = client.get(
            f"/organizations/{organization_id}/admin"
        )

        assert response.status_code == 403
        assert response.json()["detail"] == (
            "You do not have permission to perform this action."
        )

    finally:
        app.dependency_overrides.clear()