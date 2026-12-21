
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    full_name: str = Field(
        min_length=2,
        max_length=150,
    )

    email: EmailStr

    password: str = Field(
        min_length=12,
        max_length=128,
    )

    organization_name: str = Field(
        min_length=2,
        max_length=150,
    )

    industry: str = Field(
        min_length=2,
        max_length=100,
    )


class RegisterResponse(BaseModel):
    message: str
    user_id: UUID
    full_name: str
    email: EmailStr
    organization_id: UUID
    organization_name: str
    role: str

class LoginRequest(BaseModel):
    email: EmailStr

    password: str = Field(
        min_length=1,
        max_length=128,
    )


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: UUID
    full_name: str
    email: EmailStr