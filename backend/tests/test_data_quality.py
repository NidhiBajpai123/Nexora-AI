
import pandas as pd
import pytest

from backend.app.services.data_processing.quality import (
    assess_data_quality,
)


def test_assess_clean_dataset():
    dataframe = pd.DataFrame({
        "name": ["Alice", "Bob", "Charlie"],
        "age": [25, 30, 35],
    })

    result = assess_data_quality(dataframe)

    assert result["total_cells"] == 6
    assert result["missing_cells"] == 0
    assert result["duplicate_rows"] == 0
    assert result["quality_score"] == 100.0


def test_assess_missing_values():
    dataframe = pd.DataFrame({
        "name": ["Alice", None, "Charlie"],
        "age": [25, 30, None],
    })

    result = assess_data_quality(dataframe)

    assert result["missing_cells"] == 2
    assert result["missing_percentage"] == pytest.approx(33.33, abs=0.01)


def test_assess_duplicate_rows():
    dataframe = pd.DataFrame({
        "name": ["Alice", "Bob", "Alice"],
        "age": [25, 30, 25],
    })

    result = assess_data_quality(dataframe)

    assert result["duplicate_rows"] == 1
    assert result["duplicate_percentage"] == pytest.approx(33.33, abs=0.01)


def test_assess_constant_columns():
    dataframe = pd.DataFrame({
        "department": ["IT", "IT", "IT"],
        "age": [25, 30, 35],
    })

    result = assess_data_quality(dataframe)

    assert result["constant_columns"] == ["department"]


def test_assess_high_missing_columns():
    dataframe = pd.DataFrame({
        "name": ["Alice", None, None, None],
        "age": [25, 30, 35, 40],
    })

    result = assess_data_quality(dataframe)

    assert result["high_missing_columns"] == ["name"]


def test_assess_empty_dataset():
    dataframe = pd.DataFrame()

    with pytest.raises(ValueError):
        assess_data_quality(dataframe)

def test_quality_dimensions():
    dataframe = pd.DataFrame({
        "name": ["Alice", "Bob", "Charlie"],
        "age": [25, 30, 35],
    })

    result = assess_data_quality(dataframe)

    assert result["dimensions"]["completeness"] == 100.0
    assert result["dimensions"]["uniqueness"] == 100.0
    assert result["dimensions"]["validity"] is None
    assert result["dimensions"]["consistency"] is None
    assert result["dimensions"]["accuracy"] is None


def test_quality_score_with_missing_values():
    dataframe = pd.DataFrame({
        "name": ["Alice", None, "Charlie"],
        "age": [25, 30, 35],
    })

    result = assess_data_quality(dataframe)

    assert result["dimensions"]["completeness"] == pytest.approx(83.33, abs=0.01)
    assert result["dimensions"]["uniqueness"] == 100.0
    assert result["quality_score"] == pytest.approx(91.67, abs=0.01)


def test_quality_score_with_duplicates():
    dataframe = pd.DataFrame({
        "name": ["Alice", "Bob", "Alice"],
        "age": [25, 30, 25],
    })

    result = assess_data_quality(dataframe)

    assert result["dimensions"]["completeness"] == 100.0
    assert result["dimensions"]["uniqueness"] == pytest.approx(66.67, abs=0.01)
    assert result["quality_score"] == pytest.approx(83.33, abs=0.01)