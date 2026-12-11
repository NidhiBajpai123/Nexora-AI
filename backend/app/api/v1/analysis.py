
from fastapi import APIRouter

from backend.app.schemas.analysis import AnalysisRequest


router = APIRouter()


@router.post("/analyze")
async def analyze_data(request: AnalysisRequest):
    return {
        "success": True,
        "message": "Analysis request received successfully.",
        "request": request.model_dump()
    }
