
from typing import Any, TypedDict


class Recommendation(TypedDict):
    recommendation_id: str
    category: str
    priority: str
    severity: str
    title: str
    description: str
    reason: str
    suggested_action: str
    expected_benefit: str
    potential_risk: str
    affected_columns: list[str]
    evidence: dict[str, Any]


def create_recommendation(
    recommendation_id: str,
    category: str,
    priority: str,
    severity: str,
    title: str,
    description: str,
    reason: str,
    suggested_action: str,
    expected_benefit: str,
    potential_risk: str,
    affected_columns: list[str] | None = None,
    evidence: dict[str, Any] | None = None,
) -> Recommendation:
    """Create a standardised dataset recommendation."""

    return {
        "recommendation_id": recommendation_id,
        "category": category,
        "priority": priority,
        "severity": severity,
        "title": title,
        "description": description,
        "reason": reason,
        "suggested_action": suggested_action,
        "expected_benefit": expected_benefit,
        "potential_risk": potential_risk,
        "affected_columns": affected_columns or [],
        "evidence": evidence or {},
    }