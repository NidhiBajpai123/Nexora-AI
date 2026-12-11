
from pydantic import ValidationError

from backend.app.schemas.analysis import AnalysisRequest


valid_request = AnalysisRequest(
    organization_name="Nexora Technologies",
    industry="Technology",
    analysis_goal="Analyse sales performance and predict future revenue."
)

print("Valid request:")
print(valid_request.model_dump())


try:
    invalid_request = AnalysisRequest(
        organization_name="A",
        industry="Technology",
        analysis_goal="Sales"
    )
except ValidationError as error:
    print("\nValidation failed:")
    print(error)
