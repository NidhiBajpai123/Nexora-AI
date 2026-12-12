from backend.app.models.dataset import Dataset
from backend.app.models.enums import DatasetFormat, DatasetStatus
from sqlalchemy import CheckConstraint, UniqueConstraint
from sqlalchemy.orm import configure_mappers

from backend.app.db.base import Base
from backend.app.models import (
    Organization,
    OrganizationMembership,
    User,
)
from backend.app.models.enums import OrganizationRole
from backend.app.models import (
    Organization,
    OrganizationMembership,
    Project,
    User,
)


def test_all_models_are_registered():
    assert "organizations" in Base.metadata.tables
    assert "users" in Base.metadata.tables
    assert "organization_memberships" in Base.metadata.tables
    assert "projects" in Base.metadata.tables


def test_organization_model():
    organization = Organization(
        name="Nexora Technologies",
        industry="Technology",
    )

    assert organization.name == "Nexora Technologies"
    assert organization.industry == "Technology"
    assert organization.id is None


def test_user_model():
    user = User(
        full_name="Test User",
        email="test@example.com",
        password_hash="hashed_password",
    )

    assert user.full_name == "Test User"
    assert user.email == "test@example.com"
    assert user.password_hash == "hashed_password"
    assert user.is_active is None


def test_user_active_default_configuration():
    column = User.__table__.columns["is_active"]

    assert column.default.arg is True
    assert str(column.server_default.arg) == "true"
    assert column.nullable is False


def test_organization_role_values():
    assert [role.value for role in OrganizationRole] == [
        "owner",
        "admin",
        "analyst",
        "viewer",
    ]


def test_membership_unique_constraint():
    constraints = OrganizationMembership.__table__.constraints

    assert any(
        isinstance(constraint, UniqueConstraint)
        and constraint.name == "uq_organization_user"
        for constraint in constraints
    )


def test_membership_role_check_constraint():
    constraints = OrganizationMembership.__table__.constraints

    assert any(
        isinstance(constraint, CheckConstraint)
        and constraint.name == "organization_role"
        for constraint in constraints
    )


def test_membership_foreign_keys():
    table = OrganizationMembership.__table__

    organization_fk = next(
        fk for fk in table.foreign_keys
        if fk.parent.name == "organization_id"
    )
    user_fk = next(
        fk for fk in table.foreign_keys
        if fk.parent.name == "user_id"
    )

    assert organization_fk.target_fullname == "organizations.id"
    assert user_fk.target_fullname == "users.id"
    assert organization_fk.ondelete == "CASCADE"
    assert user_fk.ondelete == "CASCADE"


def test_orm_relationships():
    configure_mappers()

    assert hasattr(Organization, "memberships")
    assert hasattr(User, "memberships")
    assert hasattr(OrganizationMembership, "organization")
    assert hasattr(OrganizationMembership, "user")


def test_uuid_default_configuration():
    for model in (Organization, User, OrganizationMembership):
        column = model.__table__.columns["id"]

        assert column.default is not None
        assert column.default.is_callable

def test_project_model():
    project = Project(
        name="Sales Analytics",
        description="Analyse sales performance and trends.",
    )

    assert project.name == "Sales Analytics"
    assert project.description == "Analyse sales performance and trends."
    assert project.organization_id is None


def test_project_organization_relationship():
    assert hasattr(Project, "organization")
    assert hasattr(Organization, "projects")


def test_project_organization_foreign_key():
    column = Project.__table__.columns["organization_id"]

    assert column.nullable is False
    assert any(
        fk.target_fullname == "organizations.id"
        and fk.ondelete == "CASCADE"
        for fk in column.foreign_keys
    )


def test_project_organization_index():
    column = Project.__table__.columns["organization_id"]

    assert column.index is True
def test_dataset_model():
    dataset = Dataset(
        name="Sales Data",
        original_filename="sales.csv",
        file_format=DatasetFormat.CSV,
        file_size_bytes=1024,
        storage_key="org/project/dataset-123",
    )

    assert dataset.name == "Sales Data"
    assert dataset.original_filename == "sales.csv"
    assert dataset.file_format == DatasetFormat.CSV
    assert dataset.file_size_bytes == 1024
    assert dataset.storage_key == "org/project/dataset-123"


def test_dataset_status_default():
    column = Dataset.__table__.columns["status"]

    assert column.default.arg == DatasetStatus.UPLOADED
    assert column.server_default is not None


def test_dataset_storage_key_unique():
    column = Dataset.__table__.columns["storage_key"]

    assert column.unique is True
    assert column.nullable is False


def test_dataset_project_foreign_key():
    column = Dataset.__table__.columns["project_id"]

    assert column.nullable is False
    assert any(
        fk.target_fullname == "projects.id"
        and fk.ondelete == "CASCADE"
        for fk in column.foreign_keys
    )


def test_dataset_project_index():
    column = Dataset.__table__.columns["project_id"]

    assert column.index is True


def test_dataset_project_relationship():
    assert hasattr(Dataset, "project")
    assert hasattr(Project, "datasets")


def test_dataset_enum_values():
    assert [item.value for item in DatasetFormat] == [
        "csv", "xlsx", "xls"
    ]

    assert [item.value for item in DatasetStatus] == [
        "uploaded", "pending", "processing", "ready", "failed"
    ]


def test_dataset_file_size_type():
    column = Dataset.__table__.columns["file_size_bytes"]

    assert column.type.python_type is int
    assert column.nullable is False
