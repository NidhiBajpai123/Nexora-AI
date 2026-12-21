
from unittest.mock import MagicMock, patch
from uuid import uuid4

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.core.permissions import (
    get_current_membership,
    require_roles,
)
from backend.app.db.session import get_db
from backend.app.models.enums import OrganizationRole


client = TestClient(app)


def configure_dependencies(membership, project=None):
    mock_db = MagicMock()

    app.dependency_overrides[get_db] = lambda: mock_db
    app.dependency_overrides[get_current_membership] = (
        lambda: membership
    )

    if project is not None:
        with patch(
            "backend.app.api.v1.datasets.get_project_by_id",
            return_value=project,
        ):
            pass

    return mock_db


def clear_dependencies():
    app.dependency_overrides.clear()


def test_viewer_can_list_project_datasets():
    organization_id = uuid4()
    project_id = uuid4()

    membership = MagicMock()
    project = MagicMock()

    app.dependency_overrides[get_db] = lambda: MagicMock()
    app.dependency_overrides[get_current_membership] = (
        lambda: membership
    )

    with patch(
        "backend.app.api.v1.datasets.get_project_by_id",
        return_value=project,
    ), patch(
        "backend.app.api.v1.datasets.get_project_datasets",
        return_value=[],
    ) as mock_list:
        try:
            response = client.get(
                f"/api/v1/organizations/{organization_id}"
                f"/projects/{project_id}/datasets"
            )

            assert response.status_code == 200
            assert response.json() == []
            mock_list.assert_called_once()

        finally:
            clear_dependencies()


def test_project_not_found_when_listing_datasets():
    organization_id = uuid4()
    project_id = uuid4()

    membership = MagicMock()

    app.dependency_overrides[get_db] = lambda: MagicMock()
    app.dependency_overrides[get_current_membership] = (
        lambda: membership
    )

    with patch(
        "backend.app.api.v1.datasets.get_project_by_id",
        return_value=None,
    ):
        try:
            response = client.get(
                f"/api/v1/organizations/{organization_id}"
                f"/projects/{project_id}/datasets"
            )

            assert response.status_code == 404
            assert response.json()["error"]["message"] == (
                "Project not found."
            )

        finally:
            clear_dependencies()


def test_viewer_cannot_upload_dataset():
    organization_id = uuid4()
    project_id = uuid4()

    membership = MagicMock()
    membership.role = OrganizationRole.VIEWER

    app.dependency_overrides[get_db] = lambda: MagicMock()
    app.dependency_overrides[get_current_membership] = (
        lambda: membership
    )

    try:
        with patch(
            "backend.app.api.v1.datasets.get_project_by_id"
        ) as mock_project:
            response = client.post(
                f"/api/v1/organizations/{organization_id}"
                f"/projects/{project_id}/datasets",
                data={"name": "Sales Data"},
                files={
                    "file": (
                        "sales.csv",
                        b"sales,data\n100,200",
                        "text/csv",
                    )
                },
            )

            assert response.status_code == 403
            mock_project.assert_not_called()

    finally:
        clear_dependencies()


def test_upload_requires_authentication():
    organization_id = uuid4()
    project_id = uuid4()

    response = client.post(
        f"/api/v1/organizations/{organization_id}"
        f"/projects/{project_id}/datasets",
        data={"name": "Sales Data"},
        files={
            "file": (
                "sales.csv",
                b"sales,data\n100,200",
                "text/csv",
            )
        },
    )

    assert response.status_code == 401


def test_project_not_found_when_retrieving_dataset():
    organization_id = uuid4()
    project_id = uuid4()
    dataset_id = uuid4()

    membership = MagicMock()

    app.dependency_overrides[get_db] = lambda: MagicMock()
    app.dependency_overrides[get_current_membership] = (
        lambda: membership
    )

    with patch(
        "backend.app.api.v1.datasets.get_project_by_id",
        return_value=None,
    ):
        try:
            response = client.get(
                f"/api/v1/organizations/{organization_id}"
                f"/projects/{project_id}/datasets/{dataset_id}"
            )

            assert response.status_code == 404
            assert response.json()["error"]["message"] == (
                "Project not found."
            )

        finally:
            clear_dependencies()


def test_dataset_not_found():
    organization_id = uuid4()
    project_id = uuid4()
    dataset_id = uuid4()

    membership = MagicMock()
    project = MagicMock()

    app.dependency_overrides[get_db] = lambda: MagicMock()
    app.dependency_overrides[get_current_membership] = (
        lambda: membership
    )

    with patch(
        "backend.app.api.v1.datasets.get_project_by_id",
        return_value=project,
    ), patch(
        "backend.app.api.v1.datasets.get_dataset_by_id",
        return_value=None,
    ):
        try:
            response = client.get(
                f"/api/v1/organizations/{organization_id}"
                f"/projects/{project_id}/datasets/{dataset_id}"
            )

            assert response.status_code == 404
            assert response.json()["error"]["message"] == (
                "Dataset not found."
            )

        finally:
            clear_dependencies()