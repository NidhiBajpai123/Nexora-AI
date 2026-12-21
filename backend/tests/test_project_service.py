
from unittest.mock import MagicMock
from uuid import uuid4

from backend.app.models.project import Project
from backend.app.models.enums import OrganizationRole
from backend.app.models.organization_membership import OrganizationMembership
from backend.app.schemas.project import ProjectCreateRequest
from backend.app.services.project_service import (
    create_project,
    get_organization_projects,
    get_project_by_id,
)


def test_create_project():
    mock_db = MagicMock()
    organization_id = uuid4()

    membership = MagicMock(spec=OrganizationMembership)
    membership.organization_id = organization_id
    membership.role = OrganizationRole.ADMIN

    project_data = ProjectCreateRequest(
        name="Sales Analytics",
        description="Sales performance analysis",
    )

    result = create_project(
        db=mock_db,
        organization_id=organization_id,
        membership=membership,
        project_data=project_data,
    )

    mock_db.add.assert_called_once()

    created_project = mock_db.add.call_args.args[0]

    assert isinstance(created_project, Project)
    assert created_project.organization_id == organization_id
    assert created_project.name == "Sales Analytics"
    assert created_project.description == "Sales performance analysis"

    mock_db.commit.assert_called_once()
    mock_db.refresh.assert_called_once_with(created_project)
    assert result is created_project


def test_get_organization_projects():
    mock_db = MagicMock()
    organization_id = uuid4()

    expected_projects = [
        MagicMock(spec=Project),
        MagicMock(spec=Project),
    ]

    mock_query = mock_db.query.return_value
    mock_query.filter.return_value.order_by.return_value.all.return_value = (
        expected_projects
    )

    result = get_organization_projects(
        db=mock_db,
        organization_id=organization_id,
    )

    mock_db.query.assert_called_once_with(Project)
    mock_query.filter.assert_called_once()

    filter_condition = mock_query.filter.call_args.args[0]

    assert filter_condition.left.name == "organization_id"
    assert filter_condition.right.value == organization_id

    assert result == expected_projects


def test_get_project_by_id():
    mock_db = MagicMock()
    organization_id = uuid4()
    project_id = uuid4()

    expected_project = MagicMock(spec=Project)

    mock_query = mock_db.query.return_value
    mock_query.filter.return_value.first.return_value = expected_project

    result = get_project_by_id(
        db=mock_db,
        organization_id=organization_id,
        project_id=project_id,
    )

    mock_db.query.assert_called_once_with(Project)
    mock_query.filter.assert_called_once()

    filter_conditions = mock_query.filter.call_args.args

    assert len(filter_conditions) == 2

    filtered_columns = {
        condition.left.name: condition.right.value
        for condition in filter_conditions
    }

    assert filtered_columns["id"] == project_id
    assert filtered_columns["organization_id"] == organization_id

    assert result is expected_project


def test_get_project_by_id_returns_none_when_not_found():
    mock_db = MagicMock()
    organization_id = uuid4()
    project_id = uuid4()

    mock_query = mock_db.query.return_value
    mock_query.filter.return_value.first.return_value = None

    result = get_project_by_id(
        db=mock_db,
        organization_id=organization_id,
        project_id=project_id,
    )

    assert result is None
    mock_query.filter.assert_called_once()