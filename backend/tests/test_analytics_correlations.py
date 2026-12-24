
import numpy as np
import pandas as pd
import pytest

from backend.app.services.analytics.correlations import (
    calculate_correlations,
)


def test_pearson_positive_correlation():
    dataframe = pd.DataFrame({
        "marketing_spend": [10, 20, 30, 40, 50],
        "sales": [20, 40, 60, 80, 100],
    })

    result = calculate_correlations(dataframe)

    assert result["status"] == "available"
    assert result["method"] == "pearson"
    assert result["matrix"]["marketing_spend"]["sales"] == pytest.approx(1.0)
    assert result["pairs"][0]["direction"] == "positive"
    assert result["pairs"][0]["strength"] == "strong"


def test_pearson_negative_correlation():
    dataframe = pd.DataFrame({
        "temperature": [10, 20, 30, 40, 50],
        "heating_usage": [100, 80, 60, 40, 20],
    })

    result = calculate_correlations(dataframe)

    assert result["matrix"]["temperature"]["heating_usage"] == pytest.approx(-1.0)
    assert result["pairs"][0]["direction"] == "negative"


def test_spearman_detects_monotonic_relationship():
    dataframe = pd.DataFrame({
        "experience": [1, 2, 3, 4, 5],
        "performance": [10, 30, 20, 50, 40],
    })

    result = calculate_correlations(
        dataframe,
        method="spearman",
    )

    assert result["method"] == "spearman"
    assert result["status"] == "available"
    assert result["matrix"]["experience"]["performance"] == pytest.approx(0.8)


def test_correlation_matrix_is_symmetric():
    dataframe = pd.DataFrame({
        "a": [1, 2, 3, 4],
        "b": [4, 3, 2, 1],
        "c": [2, 4, 6, 8],
    })

    result = calculate_correlations(dataframe)
    matrix = result["matrix"]

    assert matrix["a"]["b"] == matrix["b"]["a"]
    assert matrix["a"]["c"] == matrix["c"]["a"]
    assert matrix["b"]["c"] == matrix["c"]["b"]


def test_correlation_matrix_diagonal():
    dataframe = pd.DataFrame({
        "a": [1, 2, 3, 4],
        "b": [4, 3, 2, 1],
    })

    result = calculate_correlations(dataframe)

    assert result["matrix"]["a"]["a"] == 1.0
    assert result["matrix"]["b"]["b"] == 1.0


def test_constant_columns_have_no_valid_correlation():
    dataframe = pd.DataFrame({
        "constant": [10, 10, 10, 10],
        "value": [1, 2, 3, 4],
    })

    result = calculate_correlations(dataframe)

    assert result["status"] == "insufficient_data"
    assert result["matrix"]["constant"]["value"] is None
    assert result["pairs"] == []


def test_missing_values_use_pairwise_complete_observations():
    dataframe = pd.DataFrame({
        "a": [1, 2, np.nan, 4, 5],
        "b": [2, 4, 6, 8, 10],
    })

    result = calculate_correlations(dataframe)

    assert result["status"] == "available"
    assert result["matrix"]["a"]["b"] == pytest.approx(1.0)


def test_infinite_values_are_excluded():
    dataframe = pd.DataFrame({
        "a": [1, 2, 3, np.inf, 5],
        "b": [2, 4, 6, 8, 10],
    })

    result = calculate_correlations(dataframe)

    assert result["status"] == "available"
    assert result["matrix"]["a"]["b"] == pytest.approx(1.0)


def test_boolean_columns_are_excluded():
    dataframe = pd.DataFrame({
        "a": [1, 2, 3, 4],
        "is_active": [True, False, True, False],
    })

    result = calculate_correlations(dataframe)

    assert list(result["matrix"]) == ["a"]
    assert result["status"] == "insufficient_data"


def test_non_numeric_columns_are_excluded():
    dataframe = pd.DataFrame({
        "a": [1, 2, 3, 4],
        "department": ["IT", "HR", "Sales", "IT"],
    })

    result = calculate_correlations(dataframe)

    assert list(result["matrix"]) == ["a"]
    assert result["pairs"] == []


def test_insufficient_observations():
    dataframe = pd.DataFrame({
        "a": [1, 2],
        "b": [2, 4],
    })

    result = calculate_correlations(dataframe)

    assert result["status"] == "insufficient_data"
    assert result["matrix"]["a"]["b"] is None
    assert result["pairs"] == []


def test_no_numeric_columns():
    dataframe = pd.DataFrame({
        "department": ["IT", "HR", "Sales"],
    })

    result = calculate_correlations(dataframe)

    assert result["status"] == "not_applicable"
    assert result["matrix"] == {}
    assert result["pairs"] == []


def test_invalid_method_is_rejected():
    dataframe = pd.DataFrame({
        "a": [1, 2, 3],
        "b": [3, 2, 1],
    })

    with pytest.raises(ValueError, match="pearson"):
        calculate_correlations(
            dataframe,
            method="invalid",
        )


def test_duplicate_column_names_are_rejected():
    dataframe = pd.DataFrame(
        [[1, 2], [3, 4], [5, 6]],
        columns=["value", "value"],
    )

    with pytest.raises(ValueError, match="Duplicate column names"):
        calculate_correlations(dataframe)


def test_non_dataframe_input_is_rejected():
    with pytest.raises(TypeError, match="pandas DataFrame"):
        calculate_correlations([1, 2, 3])


def test_original_dataframe_is_not_modified():
    dataframe = pd.DataFrame({
        "a": [1, 2, 3, 4],
        "b": [4, 3, 2, 1],
    })

    original = dataframe.copy(deep=True)

    calculate_correlations(dataframe)

    pd.testing.assert_frame_equal(dataframe, original)