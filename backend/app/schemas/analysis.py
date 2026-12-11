
from pydantic import BaseModel, Field


class AnalysisRequest(BaseModel):
    organization_name: str = Field(
        min_length=2,
        max_length=100
    )

    industry: str = Field(
        min_length=2,
        max_length=50
    )

    analysis_goal: str = Field(
        min_length=10,
        max_length=500
    )
