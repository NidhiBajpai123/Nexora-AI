
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.security import hash_password
from backend.app.models.user import User
from backend.app.models.organization import Organization
from backend.app.models.organization_membership import OrganizationMembership
from backend.app.models.enums import OrganizationRole
from backend.app.schemas.auth import RegisterRequest
from backend.app.core.security import hash_password
...
from backend.app.core.security import hash_password, verify_password
from backend.app.core.tokens import create_access_token


def register_user(db: Session, request: RegisterRequest):
    normalized_email = str(request.email).strip().lower()

    existing_user = db.query(User).filter(
        User.email == normalized_email
    ).first()

    if existing_user:
        raise ValueError("An account with this email already exists.")

    try:
        user = User(
            full_name=request.full_name,
            email=normalized_email,
            password_hash=hash_password(request.password),
        )

        organization = Organization(
            name=request.organization_name,
            industry=request.industry,
        )

        db.add(user)
        db.add(organization)

        db.flush()

        membership = OrganizationMembership(
            user_id=user.id,
            organization_id=organization.id,
            role=OrganizationRole.OWNER,
        )

        db.add(membership)
        db.commit()

        db.refresh(user)
        db.refresh(organization)

        return user, organization

    except IntegrityError as exc:
        db.rollback()

        existing_user = db.query(User).filter(
            User.email == normalized_email
        ).first()

        if existing_user:
            raise ValueError(
                "An account with this email already exists."
            ) from exc

        raise

    except Exception:
        db.rollback()
        raise

def login_user(db: Session, email: str, password: str):
    normalized_email = email.strip().lower()

    user = db.query(User).filter(
        User.email == normalized_email
    ).first()

    if not user or not verify_password(password, user.password_hash):
        raise ValueError("Invalid email or password.")

    if not user.is_active:
        raise ValueError("This account is inactive.")

    access_token = create_access_token(
        subject=str(user.id)
    )

    return user, access_token