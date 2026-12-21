
from uuid import UUID

from sqlalchemy.orm import Session

from backend.app.models.project import Project
from backend.app.models.organization_membership import OrganizationMembership
from backend.app.schemas.project import ProjectCreateRequest


def create_project(
    db: Session,
    organization_id: UUID,
    membership: OrganizationMembership,
    project_data: ProjectCreateRequest,
) -> Project:
    """Create a project inside an authorized organization."""

    project = Project(
        organization_id=organization_id,
        name=project_data.name,
        description=project_data.description,
    )

    db.add(project)
    db.commit()
    db.refresh(project)

    return project


def get_organization_projects(
    db: Session,
    organization_id: UUID,
) -> list[Project]:
    """Return projects belonging only to the specified organization."""

    return (
        db.query(Project)
        .filter(Project.organization_id == organization_id)
        .order_by(Project.created_at.desc())
        .all()
    )


def get_project_by_id(
    db: Session,
    organization_id: UUID,
    project_id: UUID,
) -> Project | None:
    """Find a project within the specified organization."""

    return (
        db.query(Project)
        .filter(
            Project.id == project_id,
            Project.organization_id == organization_id,
        )
        .first()
    )