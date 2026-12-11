
from fastapi import APIRouter

from backend.app.schemas.health import HealthResponse


router = APIRouter()


@router.get(
    "/health",
    response_model=HealthResponse
)
async def health_check():
    return HealthResponse(
        status="healthy",
        service="NEXORA AI API"
    )
