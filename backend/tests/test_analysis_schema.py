
import pytest
from pydantic import ValidationError

from backend.app.schemas.analysis import AnalysisRequest


def test_valid_analysis_request():
    request = AnalysisRequest(
        organization_name="Nexora Technologies",
        industry="Technology",
        analysis_goal="Analyse sales performance and predict future revenue."
    )

    assert request.organization_name == "Nexora Technologies"
    assert request.industry == "Technology"


def test_invalid_organization_name():
    with pytest.raises(ValidationError):
        AnalysisRequest(
            organization_name="A",
            industry="Technology",
            analysis_goal="Analyse sales performance."
        )


def test_invalid_analysis_goal():
    with pytest.raises(ValidationError):
        AnalysisRequest(
            organization_name="Nexora Technologies",
            industry="Technology",
            analysis_goal="Sales"
        )
