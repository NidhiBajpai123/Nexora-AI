
import numpy as np
import pandas as pd
import pytest

from backend.app.services.analytics.distributions import (
    calculate_distributions,
)


def test_numeric_distribution():
    dataframe = pd.DataFrame({
        "salary": [10000, 20000, 30000, 40000],
    })

    result = calculate_distributions(dataframe)
    distribution = result["numeric"][0]

    assert distribution["column_name"] == "salary"
    assert distribution["status"] == "available"
    assert len(distribution["bin_edges"]) == (
        len(distribution["frequencies"]) + 1
    )
    assert sum(distribution["frequencies"]) == 4
    assert distribution["outlier_count"] == 0


def test_numeric_distribution_excludes_missing_and_infinite_values():
    dataframe = pd.DataFrame({
        "value": [10.0, 20.0, np.nan, np.inf, -np.inf],
    })

    result = calculate_distributions(dataframe)
    distribution = result["numeric"][0]

    assert distribution["status"] == "available"
    assert sum(distribution["frequencies"]) == 2


def test_numeric_distribution_handles_all_missing_values():
    dataframe = pd.DataFrame({
        "value": pd.Series([np.nan, np.nan], dtype="float64"),
    })

    result = calculate_distributions(dataframe)
    distribution = result["numeric"][0]

    assert distribution["status"] == "insufficient_data"
    assert distribution["bin_edges"] == []
    assert distribution["frequencies"] == []
    assert distribution["outlier_count"] == 0
    assert distribution["unavailable_reason"] is not None


def test_numeric_distribution_handles_constant_column():
    dataframe = pd.DataFrame({
        "value": [10, 10, 10, 10],
    })

    result = calculate_distributions(dataframe)
    distribution = result["numeric"][0]

    assert distribution["status"] == "available"
    assert len(distribution["bin_edges"]) == 2
    assert distribution["frequencies"] == [4]
    assert distribution["outlier_count"] == 0


def test_numeric_distribution_detects_iqr_outliers():
    dataframe = pd.DataFrame({
        "value": [10, 11, 12, 13, 14, 100],
    })

    result = calculate_distributions(dataframe)
    distribution = result["numeric"][0]

    assert distribution["outlier_count"] == 1


def test_categorical_distribution():
    dataframe = pd.DataFrame({
        "department": ["IT", "HR", "IT", "Sales", "IT"],
    })

    result = calculate_distributions(dataframe)
    distribution = result["categorical"][0]

    assert distribution["status"] == "available"
    assert distribution["column_name"] == "department"
    assert distribution["total_categories"] == 3
    assert distribution["categories"][0]["value"] == "IT"
    assert distribution["categories"][0]["count"] == 3
    assert distribution["categories"][0]["percentage"] == 60.0


def test_categorical_distribution_excludes_missing_values():
    dataframe = pd.DataFrame({
        "department": ["IT", None, "HR", "IT"],
    })

    result = calculate_distributions(dataframe)
    distribution = result["categorical"][0]

    assert distribution["status"] == "available"
    assert sum(
        item["count"] for item in distribution["categories"]
    ) == 3


def test_categorical_distribution_handles_all_missing_values():
    dataframe = pd.DataFrame({
        "department": [None, None],
    })

    result = calculate_distributions(dataframe)
    distribution = result["categorical"][0]

    assert distribution["status"] == "insufficient_data"
    assert distribution["categories"] == []
    assert distribution["total_categories"] == 0
    assert distribution["unavailable_reason"] is not None


def test_categorical_distribution_limits_categories():
    dataframe = pd.DataFrame({
        "category": [f"Category {index}" for index in range(30)],
    })

    result = calculate_distributions(dataframe)
    distribution = result["categorical"][0]

    assert len(distribution["categories"]) == 20
    assert distribution["total_categories"] == 30


def test_boolean_columns_are_categorical():
    dataframe = pd.DataFrame({
        "is_active": [True, False, True],
    })

    result = calculate_distributions(dataframe)

    assert result["numeric"] == []
    assert len(result["categorical"]) == 1
    assert result["categorical"][0]["column_name"] == "is_active"


def test_datetime_columns_are_excluded():
    dataframe = pd.DataFrame({
        "created_at": pd.to_datetime([
            "2025-01-01",
            "2025-01-02",
        ]),
    })

    result = calculate_distributions(dataframe)

    assert result["numeric"] == []
    assert result["categorical"] == []


def test_empty_numeric_column():
    dataframe = pd.DataFrame({
        "salary": pd.Series(dtype="float64"),
    })

    result = calculate_distributions(dataframe)
    distribution = result["numeric"][0]

    assert distribution["status"] == "insufficient_data"
    assert distribution["frequencies"] == []


def test_duplicate_column_names_are_rejected():
    dataframe = pd.DataFrame(
        [[10, 20]],
        columns=["value", "value"],
    )

    with pytest.raises(ValueError, match="Duplicate column names"):
        calculate_distributions(dataframe)


def test_non_dataframe_input_is_rejected():
    with pytest.raises(TypeError, match="pandas DataFrame"):
        calculate_distributions([1, 2, 3])


def test_original_dataframe_is_not_modified():
    dataframe = pd.DataFrame({
        "salary": [10000, 20000, 30000],
        "department": ["IT", "HR", "IT"],
    })

    original = dataframe.copy(deep=True)

    calculate_distributions(dataframe)

    pd.testing.assert_frame_equal(dataframe, original)