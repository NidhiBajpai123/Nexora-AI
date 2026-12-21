from uuid import UUID

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core.dependencies import get_current_user
from backend.app.db.session import get_db
from backend.app.models.enums import OrganizationRole
from backend.app.models.organization_membership import OrganizationMembership
from backend.app.models.user import User


def get_current_membership(
    organization_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrganizationMembership:
    """
    Verify that the authenticated user belongs to the requested organization.
    """

    membership = db.query(OrganizationMembership).filter(
        OrganizationMembership.organization_id == organization_id,
        OrganizationMembership.user_id == current_user.id,
    ).first()

    if membership is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this organization.",
        )

    return membership


def require_roles(*allowed_roles: OrganizationRole):
    """
    Restrict access to users with specific organization roles.
    """

    def role_checker(
        membership: OrganizationMembership = Depends(get_current_membership),
    ) -> OrganizationMembership:

        if membership.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action.",
            )

        return membership

    return role_checker