
from backend.app.services.analytics.schemas import (
    create_analytical_insight,
    create_eda_result,
)


def test_create_analytical_insight():
    result = create_analytical_insight(
        insight_id="INSIGHT-001",
        category="distribution",
        severity="medium",
        title="High value concentration",
        description="A small number of values dominate the distribution.",
        affected_columns=["revenue"],
        evidence={"top_category_percentage": 75.0},
        suggested_action="Investigate the dominant category.",
        confidence="high",
    )

    assert result["insight_id"] == "INSIGHT-001"
    assert result["category"] == "distribution"
    assert result["severity"] == "medium"
    assert result["affected_columns"] == ["revenue"]
    assert result["evidence"]["top_category_percentage"] == 75.0
    assert result["confidence"] == "high"


def test_insight_uses_default_empty_values():
    result = create_analytical_insight(
        insight_id="INSIGHT-002",
        category="general",
        severity="low",
        title="General observation",
        description="A general analytical observation.",
    )

    assert result["affected_columns"] == []
    assert result["evidence"] == {}
    assert result["suggested_action"] == ""
    assert result["confidence"] == "medium"


def test_create_eda_result():
    dataset_summary = {
        "total_rows": 100,
        "total_columns": 4,
        "numeric_columns": 2,
        "categorical_columns": 2,
        "datetime_columns": 0,
        "duplicate_rows": 3,
    }

    descriptive_statistics = {
        "status": "available",
        "numeric_columns": {},
        "categorical_columns": {},
        "unavailable_reason": None,
    }

    distributions = {
        "numeric": [],
        "categorical": [],
    }

    correlations = {
        "status": "insufficient_data",
        "method": None,
        "matrix": {},
        "pairs": [],
        "unavailable_reason": "Insufficient numeric columns.",
    }

    result = create_eda_result(
        dataset_summary=dataset_summary,
        descriptive_statistics=descriptive_statistics,
        distributions=distributions,
        correlations=correlations,
    )

    assert result["dataset_summary"]["total_rows"] == 100
    assert result["descriptive_statistics"]["status"] == "available"
    assert result["correlations"]["status"] == "insufficient_data"
    assert result["trends"] == []
    assert result["insights"] == []
    assert result["metadata"]["status"] == "available"


def test_eda_result_accepts_custom_metadata():
    metadata = {
        "status": "available",
        "warnings": ["Some columns contain missing values."],
        "methods_used": ["pearson"],
        "analysis_version": "1.0",
    }

    result = create_eda_result(
        dataset_summary={
            "total_rows": 10,
            "total_columns": 2,
            "numeric_columns": 2,
            "categorical_columns": 0,
            "datetime_columns": 0,
            "duplicate_rows": 0,
        },
        descriptive_statistics={
            "status": "available",
            "numeric_columns": {},
            "categorical_columns": {},
            "unavailable_reason": None,
        },
        distributions={
            "numeric": [],
            "categorical": [],
        },
        correlations={
            "status": "available",
            "method": "pearson",
            "matrix": {},
            "pairs": [],
            "unavailable_reason": None,
        },
        metadata=metadata,
    )

    assert result["metadata"] == metadata
    assert len(result["metadata"]["warnings"]) == 1


def test_default_lists_are_independent():
    first = create_analytical_insight(
        "INSIGHT-001", "general", "low", "First", "First insight"
    )

    second = create_analytical_insight(
        "INSIGHT-002", "general", "low", "Second", "Second insight"
    )

    first["affected_columns"].append("salary")

    assert second["affected_columns"] == []