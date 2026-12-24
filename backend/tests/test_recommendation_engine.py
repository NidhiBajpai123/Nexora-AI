
import pandas as pd
import pytest

from backend.app.services.recommendations.recommendation_engine import (
    generate_recommendations,
)


def test_generate_recommendations_with_multiple_issues():
    dataframe = pd.DataFrame({
        "name": ["Alice", "Bob", "Alice", None],
        "salary": [50000.0, 60000.0, 50000.0, float("inf")],
        "department": ["Sales", "Sales", "Sales", "Sales"],
    })

    result = generate_recommendations(dataframe)

    assert result["summary"]["total_recommendations"] >= 4
    assert len(result["recommendations"]) == (
        result["summary"]["total_recommendations"]
    )


def test_recommendations_are_sorted_by_priority():
    dataframe = pd.DataFrame({
        "name": ["Alice", None, None, None],
        "salary": [50000, 60000, 70000, 80000],
    })

    result = generate_recommendations(dataframe)
    priorities = [
        item["priority"]
        for item in result["recommendations"]
    ]

    priority_order = {
        "critical": 0,
        "high": 1,
        "medium": 2,
        "low": 3,
    }

    assert priorities == sorted(
        priorities,
        key=lambda priority: priority_order[priority],
    )


def test_priority_counts_match_recommendations():
    dataframe = pd.DataFrame({
        "name": ["Alice", None, "Bob"],
        "salary": [50000, 60000, 70000],
    })

    result = generate_recommendations(dataframe)

    assert sum(
        result["summary"]["priority_counts"].values()
    ) == result["summary"]["total_recommendations"]


def test_clean_dataset_generates_no_recommendations():
    dataframe = pd.DataFrame({
        "name": ["Alice", "Bob", "Charlie"],
        "salary": [50000, 60000, 70000],
    })

    result = generate_recommendations(dataframe)

    assert result["summary"]["total_recommendations"] == 0
    assert result["recommendations"] == []


def test_dataset_summary():
    dataframe = pd.DataFrame({
        "name": ["Alice", "Bob"],
        "salary": [50000, 60000],
    })

    result = generate_recommendations(dataframe)

    assert result["dataset_summary"]["total_rows"] == 2
    assert result["dataset_summary"]["total_columns"] == 2
    assert result["dataset_summary"]["quality_score"] == 100.0


def test_recommendations_do_not_modify_dataframe():
    dataframe = pd.DataFrame({
        "name": ["Alice", None, "Bob"],
        "salary": [50000, 60000, 70000],
    })

    original = dataframe.copy(deep=True)

    generate_recommendations(dataframe)

    pd.testing.assert_frame_equal(dataframe, original)


def test_invalid_input_raises_type_error():
    with pytest.raises(TypeError):
        generate_recommendations({"name": ["Alice"]})


def test_empty_dataset_raises_value_error():
    dataframe = pd.DataFrame()

    with pytest.raises(ValueError):
        generate_recommendations(dataframe)
def test_outlier_recommendation_is_integrated():
    dataframe = pd.DataFrame({
        "salary": [
            50000, 51000, 52000, 53000, 54000,
            55000, 56000, 57000, 58000, 1000000,
        ],
    })

    result = generate_recommendations(dataframe)

    outlier_recommendations = [
        recommendation
        for recommendation in result["recommendations"]
        if recommendation["category"] == "outliers"
    ]

    assert len(outlier_recommendations) == 1
    assert "salary" in outlier_recommendations[0]["affected_columns"]
