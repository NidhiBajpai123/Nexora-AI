
from fastapi import APIRouter, Depends

from backend.app.core.dependencies import get_current_user
from backend.app.models.user import User
from backend.app.schemas.analysis import AnalysisRequest


router = APIRouter()


@router.post("/analyze")
async def analyze_data(
    request: AnalysisRequest,
    current_user: User = Depends(get_current_user),
):
    return {
        "success": True,
        "message": "Analysis request received successfully.",
        "request": request.model_dump(),
    }
