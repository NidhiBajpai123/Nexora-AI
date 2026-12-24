
import pandas as pd

from backend.app.services.data_processing.profiler import profile_dataset
from backend.app.services.data_processing.quality import assess_data_quality
from backend.app.services.recommendations.rules import (
    generate_missing_value_recommendations,
    generate_duplicate_recommendations,
    generate_constant_column_recommendations,
    generate_non_finite_recommendations,
    generate_high_cardinality_recommendations,
    generate_outlier_recommendations,
)
from backend.app.services.recommendations.rules import (
    generate_high_cardinality_recommendations,
)
from backend.app.services.recommendations.recommendation_engine import (
    generate_recommendations,
)
from backend.app.services.recommendations.rules import (
    generate_outlier_recommendations,
)

def test_missing_value_recommendation():
    dataframe = pd.DataFrame({
        "name": ["Alice", None, "Charlie", None],
        "salary": [50000, 60000, None, 70000],
    })

    profile = profile_dataset(dataframe)
    quality = assess_data_quality(dataframe)

    result = generate_missing_value_recommendations(quality, profile)

    assert len(result) == 1
    assert result[0]["category"] == "missing_values"
    assert result[0]["evidence"]["missing_cells"] == 3


def test_high_missing_column_recommendation():
    dataframe = pd.DataFrame({
        "name": ["Alice", None, None, None],
        "salary": [50000, 60000, 70000, 80000],
    })

    profile = profile_dataset(dataframe)
    quality = assess_data_quality(dataframe)

    result = generate_missing_value_recommendations(quality, profile)

    assert len(result) == 2
    assert result[1]["affected_columns"] == ["name"]


def test_no_missing_value_recommendation():
    dataframe = pd.DataFrame({
        "name": ["Alice", "Bob"],
        "salary": [50000, 60000],
    })

    result = generate_missing_value_recommendations(
        assess_data_quality(dataframe),
        profile_dataset(dataframe),
    )

    assert result == []


def test_duplicate_recommendation():
    dataframe = pd.DataFrame({
        "name": ["Alice", "Bob", "Alice"],
        "salary": [50000, 60000, 50000],
    })

    result = generate_duplicate_recommendations(
        assess_data_quality(dataframe)
    )

    assert len(result) == 1
    assert result[0]["category"] == "duplicates"
    assert result[0]["evidence"]["duplicate_rows"] == 1


def test_no_duplicate_recommendation():
    dataframe = pd.DataFrame({
        "name": ["Alice", "Bob"],
        "salary": [50000, 60000],
    })

    result = generate_duplicate_recommendations(
        assess_data_quality(dataframe)
    )

    assert result == []


def test_constant_column_recommendation():
    dataframe = pd.DataFrame({
        "department": ["Sales", "Sales", "Sales"],
        "salary": [50000, 60000, 70000],
    })

    result = generate_constant_column_recommendations(
        assess_data_quality(dataframe)
    )

    assert len(result) == 1
    assert result[0]["affected_columns"] == ["department"]


def test_non_finite_value_recommendation():
    dataframe = pd.DataFrame({
        "salary": [50000.0, float("inf"), 70000.0, float("-inf")],
    })

    result = generate_non_finite_recommendations(
        profile_dataset(dataframe)
    )

    assert len(result) == 1
    assert result[0]["category"] == "non_finite_values"
    assert result[0]["evidence"]["non_finite_values"] == 2


def test_no_non_finite_value_recommendation():
    dataframe = pd.DataFrame({
        "salary": [50000.0, 60000.0, 70000.0],
    })

    result = generate_non_finite_recommendations(
        profile_dataset(dataframe)
    )

    assert result == []

def test_high_cardinality_categorical_column():
    dataframe = pd.DataFrame({
        "customer_code": [f"CUST-{i}" for i in range(20)],
    })

    result = generate_high_cardinality_recommendations(
        dataframe,
        profile_dataset(dataframe),
    )

    assert len(result) == 1
    assert result[0]["category"] == "high_cardinality"
    assert result[0]["affected_columns"] == ["customer_code"]

def test_high_cardinality_recommendation_is_integrated():
    dataframe = pd.DataFrame({
        "customer_code": [f"CUST-{i}" for i in range(20)],
    })

    result = generate_recommendations(dataframe)

    cardinality_recommendations = [
        item
        for item in result["recommendations"]
        if item["category"] == "high_cardinality"
    ]

    assert len(cardinality_recommendations) == 1
    assert cardinality_recommendations[0]["affected_columns"] == [
        "customer_code"
    ]

def test_outlier_recommendation_detects_extreme_values():
    dataframe = pd.DataFrame({
        "salary": [10, 11, 12, 13, 14, 15, 16, 17, 18, 1000],
    })

    result = generate_outlier_recommendations(dataframe)

    assert len(result) == 1
    assert result[0]["category"] == "outliers"
    assert result[0]["affected_columns"] == ["salary"]
    assert result[0]["evidence"]["outlier_count"] == 1


def test_outlier_recommendation_ignores_normal_values():
    dataframe = pd.DataFrame({
        "salary": [10, 11, 12, 13, 14, 15, 16, 17, 18, 19],
    })

    result = generate_outlier_recommendations(dataframe)

    assert result == []


def test_outlier_recommendation_ignores_boolean_columns():
    dataframe = pd.DataFrame({
        "is_active": [True, False, True, False],
    })

    result = generate_outlier_recommendations(dataframe)

    assert result == []

def test_outlier_recommendation_is_integrated():
    dataframe = pd.DataFrame({
        "salary": [
            50000,
            51000,
            52000,
            53000,
            54000,
            55000,
            56000,
            57000,
            58000,
            1000000,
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