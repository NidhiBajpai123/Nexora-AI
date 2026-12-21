from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.schemas.auth import (
    RegisterRequest,
    RegisterResponse,
    LoginRequest,
    LoginResponse,
)
from backend.app.services.auth_service import register_user, login_user


router = APIRouter()


@router.post(
    "/auth/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    request: RegisterRequest,
    db: Session = Depends(get_db),
):
    try:
        user, organization = register_user(db, request)

        return RegisterResponse(
            message="Registration successful.",
            user_id=user.id,
            full_name=user.full_name,
            email=user.email,
            organization_id=organization.id,
            organization_name=organization.name,
            role="owner",
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
    
@router.post(
    "/auth/login",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
)
def login(
    request: LoginRequest,
    db: Session = Depends(get_db),
):
    try:
        user, access_token = login_user(
            db,
            request.email,
            request.password,
        )

        return LoginResponse(
            access_token=access_token,
            user_id=user.id,
            full_name=user.full_name,
            email=user.email,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc