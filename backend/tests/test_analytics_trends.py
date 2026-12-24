
import pandas as pd
import pytest

from backend.app.services.analytics.trends import analyze_trend


def test_increasing_trend():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01", "2025-02-01", "2025-03-01"],
        "sales": [100, 150, 200],
    })

    result = analyze_trend(dataframe, "date", "sales")

    assert result["status"] == "available"
    assert result["direction"] == "increasing"
    assert len(result["observations"]) == 3
    assert result["observations"][1]["absolute_change"] == 50
    assert result["observations"][1]["percentage_change"] == 50


def test_decreasing_trend():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01", "2025-02-01", "2025-03-01"],
        "sales": [300, 200, 100],
    })

    result = analyze_trend(dataframe, "date", "sales")

    assert result["direction"] == "decreasing"


def test_stable_trend():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01", "2025-02-01", "2025-03-01"],
        "sales": [100, 100, 100],
    })

    result = analyze_trend(dataframe, "date", "sales")

    assert result["direction"] == "stable"


def test_observations_are_sorted_chronologically():
    dataframe = pd.DataFrame({
        "date": ["2025-03-01", "2025-01-01", "2025-02-01"],
        "sales": [300, 100, 200],
    })

    result = analyze_trend(dataframe, "date", "sales")

    timestamps = [
        observation["timestamp"]
        for observation in result["observations"]
    ]

    assert timestamps == sorted(timestamps)


def test_missing_dates_are_excluded():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01", None, "2025-03-01"],
        "sales": [100, 200, 300],
    })

    result = analyze_trend(dataframe, "date", "sales")

    assert result["status"] == "available"
    assert len(result["observations"]) == 2


def test_invalid_dates_are_excluded():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01", "invalid-date", "2025-03-01"],
        "sales": [100, 200, 300],
    })

    result = analyze_trend(dataframe, "date", "sales")

    assert result["status"] == "available"
    assert len(result["observations"]) == 2


def test_missing_numeric_values_are_excluded():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01", "2025-02-01", "2025-03-01"],
        "sales": [100, None, 300],
    })

    result = analyze_trend(dataframe, "date", "sales")

    assert len(result["observations"]) == 2


def test_infinite_numeric_values_are_excluded():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01", "2025-02-01", "2025-03-01"],
        "sales": [100, float("inf"), 300],
    })

    result = analyze_trend(dataframe, "date", "sales")

    assert len(result["observations"]) == 2


def test_duplicate_timestamps_are_aggregated():
    dataframe = pd.DataFrame({
        "date": [
            "2025-01-01",
            "2025-01-01",
            "2025-02-01",
        ],
        "sales": [100, 200, 300],
    })

    result = analyze_trend(dataframe, "date", "sales")

    assert len(result["observations"]) == 2
    assert result["observations"][0]["value"] == 150


def test_percentage_change_when_previous_value_is_zero():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01", "2025-02-01"],
        "sales": [0, 100],
    })

    result = analyze_trend(dataframe, "date", "sales")

    assert result["observations"][1]["absolute_change"] == 100
    assert result["observations"][1]["percentage_change"] is None


def test_first_observation_has_no_change():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01", "2025-02-01"],
        "sales": [100, 150],
    })

    result = analyze_trend(dataframe, "date", "sales")

    first = result["observations"][0]

    assert first["absolute_change"] is None
    assert first["percentage_change"] is None


def test_missing_time_column():
    dataframe = pd.DataFrame({
        "sales": [100, 200],
    })

    result = analyze_trend(dataframe, "date", "sales")

    assert result["status"] == "unavailable"
    assert result["observations"] == []


def test_missing_value_column():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01", "2025-02-01"],
    })

    result = analyze_trend(dataframe, "date", "sales")

    assert result["status"] == "unavailable"
    assert result["observations"] == []


def test_non_numeric_value_column():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01", "2025-02-01"],
        "sales": ["low", "high"],
    })

    result = analyze_trend(dataframe, "date", "sales")

    assert result["status"] == "not_applicable"


def test_same_time_and_value_column():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01", "2025-02-01"],
    })

    result = analyze_trend(dataframe, "date", "date")

    assert result["status"] == "not_applicable"


def test_insufficient_observations():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01"],
        "sales": [100],
    })

    result = analyze_trend(dataframe, "date", "sales")

    assert result["status"] == "insufficient_data"
    assert result["observations"] == []


def test_non_dataframe_input():
    with pytest.raises(TypeError):
        analyze_trend([1, 2, 3], "date", "sales")


def test_duplicate_column_names():
    dataframe = pd.DataFrame(
        [[1, 100], [2, 200]],
        columns=["date", "date"],
    )

    with pytest.raises(ValueError):
        analyze_trend(dataframe, "date", "date")


def test_original_dataframe_is_not_modified():
    dataframe = pd.DataFrame({
        "date": ["2025-03-01", "2025-01-01", "2025-02-01"],
        "sales": [300, 100, 200],
    })

    original = dataframe.copy(deep=True)

    analyze_trend(dataframe, "date", "sales")

    pd.testing.assert_frame_equal(dataframe, original)