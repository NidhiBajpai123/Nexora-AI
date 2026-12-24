
from typing import Any, Literal, TypedDict


AnalysisSectionStatus = Literal[
    "available",
    "unavailable",
    "insufficient_data",
    "not_applicable",
]


class DatasetSummary(TypedDict):
    total_rows: int
    total_columns: int
    numeric_columns: int
    categorical_columns: int
    datetime_columns: int
    duplicate_rows: int


class DescriptiveStatistics(TypedDict):
    status: AnalysisSectionStatus
    numeric_columns: dict[str, dict[str, Any]]
    categorical_columns: dict[str, dict[str, Any]]
    unavailable_reason: str | None


class NumericDistribution(TypedDict):
    status: AnalysisSectionStatus
    column_name: str
    bin_edges: list[float]
    frequencies: list[int]
    outlier_count: int
    unavailable_reason: str | None


class CategoricalDistribution(TypedDict):
    status: AnalysisSectionStatus
    column_name: str
    categories: list[dict[str, Any]]
    total_categories: int
    unavailable_reason: str | None


class DistributionResults(TypedDict):
    numeric: list[NumericDistribution]
    categorical: list[CategoricalDistribution]


class CorrelationPair(TypedDict):
    column_1: str
    column_2: str
    coefficient: float
    strength: str
    direction: str


class CorrelationResults(TypedDict):
    status: AnalysisSectionStatus
    method: str | None
    matrix: dict[str, dict[str, float | None]]
    pairs: list[CorrelationPair]
    unavailable_reason: str | None


class TrendResult(TypedDict):
    status: AnalysisSectionStatus
    time_column: str | None
    value_column: str | None
    observations: list[dict[str, Any]]
    direction: str | None
    unavailable_reason: str | None


class AnalyticalInsight(TypedDict):
    insight_id: str
    category: str
    severity: str
    title: str
    description: str
    affected_columns: list[str]
    evidence: dict[str, Any]
    suggested_action: str
    confidence: str


class AnalysisMetadata(TypedDict):
    status: AnalysisSectionStatus
    warnings: list[str]
    methods_used: list[str]
    analysis_version: str


class EDAResult(TypedDict):
    dataset_summary: DatasetSummary
    descriptive_statistics: DescriptiveStatistics
    distributions: DistributionResults
    correlations: CorrelationResults
    trends: list[TrendResult]
    insights: list[AnalyticalInsight]
    metadata: AnalysisMetadata


def create_analytical_insight(
    insight_id: str,
    category: str,
    severity: str,
    title: str,
    description: str,
    affected_columns: list[str] | None = None,
    evidence: dict[str, Any] | None = None,
    suggested_action: str = "",
    confidence: str = "medium",
) -> AnalyticalInsight:
    """Create a standardised analytical insight."""

    return {
        "insight_id": insight_id,
        "category": category,
        "severity": severity,
        "title": title,
        "description": description,
        "affected_columns": (
            affected_columns if affected_columns is not None else []
        ),
        "evidence": evidence if evidence is not None else {},
        "suggested_action": suggested_action,
        "confidence": confidence,
    }


def create_eda_result(
    dataset_summary: DatasetSummary,
    descriptive_statistics: DescriptiveStatistics,
    distributions: DistributionResults,
    correlations: CorrelationResults,
    trends: list[TrendResult] | None = None,
    insights: list[AnalyticalInsight] | None = None,
    metadata: AnalysisMetadata | None = None,
) -> EDAResult:
    """Create a standardised EDA response."""

    if metadata is None:
        metadata = {
            "status": "available",
            "warnings": [],
            "methods_used": [],
            "analysis_version": "1.0",
        }

    return {
        "dataset_summary": dataset_summary,
        "descriptive_statistics": descriptive_statistics,
        "distributions": distributions,
        "correlations": correlations,
        "trends": trends if trends is not None else [],
        "insights": insights if insights is not None else [],
        "metadata": metadata,
    }