
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock, patch
from uuid import uuid4

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.core.permissions import get_current_membership
from backend.app.db.session import get_db
from backend.app.models.enums import OrganizationRole


client = TestClient(app)


def create_mock_membership(role):
    membership = MagicMock()
    membership.organization_id = uuid4()
    membership.user_id = uuid4()
    membership.role = role
    return membership


def create_mock_project(organization_id):
    now = datetime.now(timezone.utc)

    return SimpleNamespace(
        id=uuid4(),
        organization_id=organization_id,
        name="Sales Analytics",
        description="Sales performance analysis",
        created_at=now,
        updated_at=now,
    )


def configure_dependencies(membership):
    mock_db = MagicMock()

    app.dependency_overrides[get_current_membership] = (
        lambda: membership
    )
    app.dependency_overrides[get_db] = lambda: mock_db

    return mock_db


def test_admin_can_create_project():
    membership = create_mock_membership(
        OrganizationRole.ADMIN
    )
    mock_db = configure_dependencies(membership)
    project = create_mock_project(membership.organization_id)

    try:
        with patch(
            "backend.app.api.v1.projects.create_project",
            return_value=project,
        ) as mock_create:
            response = client.post(
                f"/api/v1/organizations/{membership.organization_id}/projects",
                json={
                    "name": "Sales Analytics",
                    "description": "Sales performance analysis",
                },
            )

        assert response.status_code == 201
        assert response.json()["name"] == "Sales Analytics"
        mock_create.assert_called_once()

    finally:
        app.dependency_overrides.clear()


def test_viewer_cannot_create_project():
    membership = create_mock_membership(
        OrganizationRole.VIEWER
    )
    configure_dependencies(membership)

    try:
        response = client.post(
            f"/api/v1/organizations/{membership.organization_id}/projects",
            json={
                "name": "Sales Analytics",
                "description": "Sales performance analysis",
            },
        )

        assert response.status_code == 403

    finally:
        app.dependency_overrides.clear()


def test_member_can_list_organization_projects():
    membership = create_mock_membership(
        OrganizationRole.ANALYST
    )
    configure_dependencies(membership)

    projects = [
        create_mock_project(membership.organization_id),
        create_mock_project(membership.organization_id),
    ]

    try:
        with patch(
            "backend.app.api.v1.projects.get_organization_projects",
            return_value=projects,
        ) as mock_list:
            response = client.get(
                f"/api/v1/organizations/{membership.organization_id}/projects"
            )

        assert response.status_code == 200
        assert len(response.json()) == 2
        mock_list.assert_called_once_with(
            db=mock_list.call_args.kwargs["db"],
            organization_id=membership.organization_id,
        )

    finally:
        app.dependency_overrides.clear()


def test_member_can_retrieve_project():
    membership = create_mock_membership(
        OrganizationRole.VIEWER
    )
    configure_dependencies(membership)

    project = create_mock_project(membership.organization_id)

    try:
        with patch(
            "backend.app.api.v1.projects.get_project_by_id",
            return_value=project,
        ):
            response = client.get(
                f"/api/v1/organizations/{membership.organization_id}/projects/{project.id}"
            )

        assert response.status_code == 200
        assert response.json()["id"] == str(project.id)

    finally:
        app.dependency_overrides.clear()


def test_project_not_found_in_organization():
    membership = create_mock_membership(
        OrganizationRole.ANALYST
    )
    configure_dependencies(membership)

    project_id = uuid4()

    try:
        with patch(
            "backend.app.api.v1.projects.get_project_by_id",
            return_value=None,
        ):
            response = client.get(
                f"/api/v1/organizations/{membership.organization_id}/projects/{project_id}"
            )

        assert response.status_code == 404
        assert response.json()["error"]["message"] == (
            "Project not found."
        )

    finally:
        app.dependency_overrides.clear()