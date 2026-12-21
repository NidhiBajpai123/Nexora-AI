
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core.permissions import (
    get_current_membership,
    require_roles,
)
from backend.app.db.session import get_db
from backend.app.models.enums import OrganizationRole
from backend.app.models.organization_membership import OrganizationMembership
from backend.app.schemas.project import (
    ProjectCreateRequest,
    ProjectResponse,
)
from backend.app.services.project_service import (
    create_project,
    get_organization_projects,
    get_project_by_id,
)


router = APIRouter()


@router.post(
    "/organizations/{organization_id}/projects",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_organization_project(
    organization_id: UUID,
    project_data: ProjectCreateRequest,
    membership: OrganizationMembership = Depends(
        require_roles(
            OrganizationRole.OWNER,
            OrganizationRole.ADMIN,
            OrganizationRole.ANALYST,
        )
    ),
    db: Session = Depends(get_db),
):
    return create_project(
        db=db,
        organization_id=organization_id,
        membership=membership,
        project_data=project_data,
    )


@router.get(
    "/organizations/{organization_id}/projects",
    response_model=list[ProjectResponse],
)
def list_organization_projects(
    organization_id: UUID,
    membership: OrganizationMembership = Depends(
        get_current_membership
    ),
    db: Session = Depends(get_db),
):
    return get_organization_projects(
        db=db,
        organization_id=organization_id,
    )


@router.get(
    "/organizations/{organization_id}/projects/{project_id}",
    response_model=ProjectResponse,
)
def retrieve_organization_project(
    organization_id: UUID,
    project_id: UUID,
    membership: OrganizationMembership = Depends(
        get_current_membership
    ),
    db: Session = Depends(get_db),
):
    project = get_project_by_id(
        db=db,
        organization_id=organization_id,
        project_id=project_id,
    )

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found.",
        )

    return project