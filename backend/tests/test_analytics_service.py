
import pandas as pd
import pytest

from backend.app.services.analytics.analytics_service import (
    run_exploratory_data_analysis,
)


def create_sample_dataframe():
    return pd.DataFrame({
        "date": [
            "2025-01-01",
            "2025-01-02",
            "2025-01-03",
            "2025-01-04",
            "2025-01-05",
        ],
        "sales": [100, 120, 140, 160, 180],
        "profit": [10, 15, 20, 25, 30],
        "region": ["North", "South", "North", "West", "South"],
    })


def test_eda_returns_complete_response_structure():
    dataframe = create_sample_dataframe()

    result = run_exploratory_data_analysis(dataframe)

    expected_keys = {
        "dataset_summary",
        "descriptive_statistics",
        "distributions",
        "correlations",
        "trends",
        "insights",
        "metadata",
    }

    assert set(result.keys()) == expected_keys


def test_eda_builds_correct_dataset_summary():
    dataframe = create_sample_dataframe()

    result = run_exploratory_data_analysis(dataframe)

    summary = result["dataset_summary"]

    assert summary["total_rows"] == 5
    assert summary["total_columns"] == 4
    assert summary["numeric_columns"] == 2
    assert summary["categorical_columns"] == 1
    assert summary["datetime_columns"] == 1
    assert summary["duplicate_rows"] == 0


def test_eda_integrates_descriptive_statistics():
    dataframe = create_sample_dataframe()

    result = run_exploratory_data_analysis(dataframe)

    descriptive = result["descriptive_statistics"]

    assert descriptive["status"] == "available"
    assert "sales" in descriptive["numeric_columns"]
    assert "profit" in descriptive["numeric_columns"]


def test_eda_integrates_distributions():
    dataframe = create_sample_dataframe()

    result = run_exploratory_data_analysis(dataframe)

    distributions = result["distributions"]

    assert len(distributions["numeric"]) == 2
    assert len(distributions["categorical"]) == 1


def test_eda_integrates_correlations():
    dataframe = create_sample_dataframe()

    result = run_exploratory_data_analysis(dataframe)

    correlations = result["correlations"]

    assert correlations["status"] == "available"
    assert correlations["method"] == "pearson"
    assert len(correlations["pairs"]) == 1


def test_eda_detects_datetime_strings_and_generates_trends():
    dataframe = create_sample_dataframe()

    result = run_exploratory_data_analysis(dataframe)

    assert result["dataset_summary"]["datetime_columns"] == 1
    assert len(result["trends"]) == 2

    sales_trend = next(
        trend
        for trend in result["trends"]
        if trend["value_column"] == "sales"
    )

    assert sales_trend["status"] == "available"
    assert sales_trend["direction"] == "increasing"


def test_eda_generates_insights():
    dataframe = create_sample_dataframe()

    result = run_exploratory_data_analysis(dataframe)

    assert isinstance(result["insights"], list)


def test_eda_supports_spearman_correlation():
    dataframe = create_sample_dataframe()

    result = run_exploratory_data_analysis(
        dataframe,
        correlation_method="spearman",
    )

    assert result["correlations"]["method"] == "spearman"


def test_eda_warns_when_datetime_column_is_missing():
    dataframe = pd.DataFrame({
        "sales": [100, 200, 300],
        "profit": [10, 20, 30],
    })

    result = run_exploratory_data_analysis(dataframe)

    assert result["trends"] == []
    assert any(
        "No suitable datetime column" in warning
        for warning in result["metadata"]["warnings"]
    )


def test_eda_rejects_duplicate_column_names():
    dataframe = pd.DataFrame(
        [[100, 200], [150, 250]],
        columns=["sales", "sales"],
    )

    with pytest.raises(ValueError, match="Duplicate column names"):
        run_exploratory_data_analysis(dataframe)


def test_eda_rejects_invalid_correlation_method():
    dataframe = create_sample_dataframe()

    with pytest.raises(ValueError, match="correlation_method"):
        run_exploratory_data_analysis(
            dataframe,
            correlation_method="invalid",
        )


def test_eda_rejects_non_dataframe_input():
    with pytest.raises(TypeError, match="pandas DataFrame"):
        run_exploratory_data_analysis([1, 2, 3])


def test_eda_does_not_modify_original_dataframe():
    dataframe = create_sample_dataframe()
    original = dataframe.copy(deep=True)

    run_exploratory_data_analysis(dataframe)

    pd.testing.assert_frame_equal(dataframe, original)


def test_eda_handles_empty_dataframe_with_columns():
    dataframe = pd.DataFrame({
        "sales": pd.Series(dtype="float64"),
        "region": pd.Series(dtype="object"),
    })

    result = run_exploratory_data_analysis(dataframe)

    assert result["dataset_summary"]["total_rows"] == 0
    assert result["dataset_summary"]["total_columns"] == 2


def test_eda_rejects_dataframe_without_columns():
    dataframe = pd.DataFrame()

    with pytest.raises(ValueError, match="without columns"):
        run_exploratory_data_analysis(dataframe)