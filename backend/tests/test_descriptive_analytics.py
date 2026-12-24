
import numpy as np
import pandas as pd
import pytest

from backend.app.services.analytics.descriptive import (
    calculate_descriptive_statistics,
)


def test_numeric_descriptive_statistics():
    dataframe = pd.DataFrame({
        "salary": [10000, 20000, 30000, 40000],
    })

    result = calculate_descriptive_statistics(dataframe)

    statistics = result["numeric_columns"]["salary"]

    assert result["status"] == "available"
    assert statistics["mean"] == 25000.0
    assert statistics["median"] == 25000.0
    assert statistics["minimum"] == 10000.0
    assert statistics["maximum"] == 40000.0
    assert statistics["range"] == 30000.0
    assert statistics["valid_count"] == 4
    assert statistics["quartiles"]["q1"] == 17500.0
    assert statistics["quartiles"]["q3"] == 32500.0


def test_numeric_statistics_exclude_missing_and_infinite_values():
    dataframe = pd.DataFrame({
        "value": [10.0, 20.0, np.nan, np.inf, -np.inf],
    })

    result = calculate_descriptive_statistics(dataframe)
    statistics = result["numeric_columns"]["value"]

    assert statistics["valid_count"] == 2
    assert statistics["missing_count"] == 1
    assert statistics["non_finite_count"] == 2
    assert statistics["mean"] == 15.0
    assert statistics["minimum"] == 10.0
    assert statistics["maximum"] == 20.0


def test_numeric_statistics_handle_all_missing_values():
    dataframe = pd.DataFrame({
        "value": [np.nan, np.nan],
    })

    result = calculate_descriptive_statistics(dataframe)
    statistics = result["numeric_columns"]["value"]

    assert statistics["valid_count"] == 0
    assert statistics["mean"] is None
    assert statistics["median"] is None
    assert statistics["standard_deviation"] is None


def test_categorical_statistics():
    dataframe = pd.DataFrame({
        "department": ["Sales", "IT", "Sales", "HR", "Sales"],
    })

    result = calculate_descriptive_statistics(dataframe)
    statistics = result["categorical_columns"]["department"]

    assert statistics["unique_values"] == 3
    assert statistics["valid_count"] == 5
    assert statistics["dominant_category"] == "Sales"
    assert statistics["categories"][0]["value"] == "Sales"
    assert statistics["categories"][0]["count"] == 3
    assert statistics["categories"][0]["percentage"] == 60.0


def test_categorical_statistics_handle_missing_values():
    dataframe = pd.DataFrame({
        "department": ["IT", None, "HR", "IT"],
    })

    result = calculate_descriptive_statistics(dataframe)
    statistics = result["categorical_columns"]["department"]

    assert statistics["valid_count"] == 3
    assert statistics["missing_count"] == 1
    assert statistics["dominant_category"] == "IT"


def test_boolean_columns_are_treated_as_categorical():
    dataframe = pd.DataFrame({
        "is_active": [True, False, True],
    })

    result = calculate_descriptive_statistics(dataframe)

    assert "is_active" in result["categorical_columns"]
    assert "is_active" not in result["numeric_columns"]


def test_datetime_columns_are_excluded():
    dataframe = pd.DataFrame({
        "created_at": pd.to_datetime([
            "2025-01-01",
            "2025-01-02",
        ]),
    })

    result = calculate_descriptive_statistics(dataframe)

    assert result["status"] == "not_applicable"
    assert result["numeric_columns"] == {}
    assert result["categorical_columns"] == {}


def test_empty_dataframe_with_columns():
    dataframe = pd.DataFrame({
        "salary": pd.Series(dtype="float64"),
    })

    result = calculate_descriptive_statistics(dataframe)

    assert result["status"] == "insufficient_data"
    assert result["numeric_columns"]["salary"]["valid_count"] == 0


def test_dataframe_without_supported_columns():
    dataframe = pd.DataFrame({
        "created_at": pd.to_datetime(["2025-01-01"]),
    })

    result = calculate_descriptive_statistics(dataframe)

    assert result["status"] == "not_applicable"
    assert result["unavailable_reason"] is not None


def test_duplicate_column_names_are_rejected():
    dataframe = pd.DataFrame(
        [[10, 20]],
        columns=["value", "value"],
    )

    with pytest.raises(ValueError, match="Duplicate column names"):
        calculate_descriptive_statistics(dataframe)


def test_original_dataframe_is_not_modified():
    dataframe = pd.DataFrame({
        "salary": [10000, 20000, np.nan],
        "department": ["IT", "HR", "IT"],
    })

    original = dataframe.copy(deep=True)

    calculate_descriptive_statistics(dataframe)

    pd.testing.assert_frame_equal(dataframe, original)


def test_categorical_output_limits_top_categories():
    dataframe = pd.DataFrame({
        "category": [f"Category {index}" for index in range(30)],
    })

    result = calculate_descriptive_statistics(dataframe)
    statistics = result["categorical_columns"]["category"]

    assert len(statistics["categories"]) == 20
    assert statistics["unique_values"] == 30
    assert statistics["omitted_categories"] == 10


def test_nullable_integer_dtype_is_supported():
    dataframe = pd.DataFrame({
        "value": pd.Series([10, 20, None], dtype="Int64"),
    })

    result = calculate_descriptive_statistics(dataframe)

    assert result["numeric_columns"]["value"]["mean"] == 15.0
    assert result["numeric_columns"]["value"]["missing_count"] == 1