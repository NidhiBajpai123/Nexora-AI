
from backend.app.services.analytics.insight_engine import (
    generate_analytical_insights,
)


def _empty_descriptive_statistics():
    return {
        "status": "available",
        "numeric_columns": {},
        "categorical_columns": {},
        "unavailable_reason": None,
    }


def _empty_correlations():
    return {
        "status": "not_applicable",
        "method": "pearson",
        "matrix": {},
        "pairs": [],
    }


def test_missing_value_insight():
    descriptive = _empty_descriptive_statistics()
    descriptive["numeric_columns"]["salary"] = {
        "total_count": 100,
        "valid_count": 70,
        "missing_count": 30,
        "non_finite_count": 0,
        "skewness": 0.1,
    }

    result = generate_analytical_insights(
        descriptive,
        _empty_correlations(),
        [],
    )

    assert len(result) == 1
    assert result[0]["category"] == "data_quality"
    assert result[0]["evidence"]["missing_percentage"] == 30.0


def test_high_missing_value_severity():
    descriptive = _empty_descriptive_statistics()
    descriptive["numeric_columns"]["salary"] = {
        "total_count": 100,
        "valid_count": 40,
        "missing_count": 60,
        "non_finite_count": 0,
        "skewness": 0.1,
    }

    result = generate_analytical_insights(
        descriptive,
        _empty_correlations(),
        [],
    )

    assert result[0]["severity"] == "high"


def test_missing_values_below_threshold_are_ignored():
    descriptive = _empty_descriptive_statistics()
    descriptive["numeric_columns"]["salary"] = {
        "total_count": 100,
        "valid_count": 85,
        "missing_count": 15,
        "non_finite_count": 0,
        "skewness": 0.1,
    }

    result = generate_analytical_insights(
        descriptive,
        _empty_correlations(),
        [],
    )

    assert result == []


def test_categorical_missing_value_insight():
    descriptive = _empty_descriptive_statistics()
    descriptive["categorical_columns"]["department"] = {
        "total_count": 100,
        "valid_count": 70,
        "missing_count": 30,
        "unique_values": 5,
    }

    result = generate_analytical_insights(
        descriptive,
        _empty_correlations(),
        [],
    )

    assert len(result) == 1
    assert result[0]["affected_columns"] == ["department"]


def test_non_finite_value_insight():
    descriptive = _empty_descriptive_statistics()
    descriptive["numeric_columns"]["revenue"] = {
        "total_count": 100,
        "valid_count": 80,
        "missing_count": 0,
        "non_finite_count": 20,
        "skewness": 0.1,
    }

    result = generate_analytical_insights(
        descriptive,
        _empty_correlations(),
        [],
    )

    assert len(result) == 1
    assert result[0]["category"] == "data_quality"
    assert result[0]["evidence"]["non_finite_count"] == 20


def test_non_finite_values_below_threshold_are_ignored():
    descriptive = _empty_descriptive_statistics()
    descriptive["numeric_columns"]["revenue"] = {
        "total_count": 100,
        "valid_count": 98,
        "missing_count": 0,
        "non_finite_count": 2,
        "skewness": 0.1,
    }

    result = generate_analytical_insights(
        descriptive,
        _empty_correlations(),
        [],
    )

    assert result == []


def test_positive_skewness_insight():
    descriptive = _empty_descriptive_statistics()
    descriptive["numeric_columns"]["income"] = {
        "total_count": 100,
        "valid_count": 100,
        "missing_count": 0,
        "non_finite_count": 0,
        "skewness": 1.5,
    }

    result = generate_analytical_insights(
        descriptive,
        _empty_correlations(),
        [],
    )

    assert len(result) == 1
    assert result[0]["category"] == "distribution"
    assert result[0]["evidence"]["direction"] == "positively skewed"


def test_negative_skewness_insight():
    descriptive = _empty_descriptive_statistics()
    descriptive["numeric_columns"]["score"] = {
        "total_count": 100,
        "valid_count": 100,
        "missing_count": 0,
        "non_finite_count": 0,
        "skewness": -1.2,
    }

    result = generate_analytical_insights(
        descriptive,
        _empty_correlations(),
        [],
    )

    assert len(result) == 1
    assert result[0]["evidence"]["direction"] == "negatively skewed"


def test_mild_skewness_insight():
    descriptive = _empty_descriptive_statistics()
    descriptive["numeric_columns"]["score"] = {
        "total_count": 100,
        "valid_count": 100,
        "missing_count": 0,
        "non_finite_count": 0,
        "skewness": 0.6,
    }

    result = generate_analytical_insights(
        descriptive,
        _empty_correlations(),
        [],
    )

    assert len(result) == 1
    assert result[0]["severity"] == "medium"


def test_insignificant_skewness_is_ignored():
    descriptive = _empty_descriptive_statistics()
    descriptive["numeric_columns"]["score"] = {
        "total_count": 100,
        "valid_count": 100,
        "missing_count": 0,
        "non_finite_count": 0,
        "skewness": 0.2,
    }

    result = generate_analytical_insights(
        descriptive,
        _empty_correlations(),
        [],
    )

    assert result == []


def test_strong_positive_correlation_insight():
    correlations = {
        "status": "available",
        "method": "pearson",
        "pairs": [{
            "column_1": "sales",
            "column_2": "marketing",
            "coefficient": 0.9,
            "strength": "strong",
            "direction": "positive",
        }],
    }

    result = generate_analytical_insights(
        _empty_descriptive_statistics(),
        correlations,
        [],
    )

    assert len(result) == 1
    assert result[0]["category"] == "relationship"
    assert result[0]["evidence"]["coefficient"] == 0.9


def test_strong_negative_correlation_insight():
    correlations = {
        "status": "available",
        "method": "spearman",
        "pairs": [{
            "column_1": "price",
            "column_2": "demand",
            "coefficient": -0.85,
            "strength": "strong",
            "direction": "negative",
        }],
    }

    result = generate_analytical_insights(
        _empty_descriptive_statistics(),
        correlations,
        [],
    )

    assert len(result) == 1
    assert result[0]["evidence"]["direction"] == "negative"


def test_weak_correlation_is_ignored():
    correlations = {
        "status": "available",
        "method": "pearson",
        "pairs": [{
            "column_1": "a",
            "column_2": "b",
            "coefficient": 0.2,
            "strength": "weak",
            "direction": "positive",
        }],
    }

    result = generate_analytical_insights(
        _empty_descriptive_statistics(),
        correlations,
        [],
    )

    assert result == []


def test_unavailable_correlations_are_ignored():
    correlations = {
        "status": "insufficient_data",
        "method": "pearson",
        "pairs": [{
            "column_1": "a",
            "column_2": "b",
            "coefficient": 0.9,
            "strength": "strong",
            "direction": "positive",
        }],
    }

    result = generate_analytical_insights(
        _empty_descriptive_statistics(),
        correlations,
        [],
    )

    assert result == []


def test_increasing_trend_insight():
    trends = [{
        "status": "available",
        "time_column": "date",
        "value_column": "revenue",
        "direction": "increasing",
        "observations": [
            {"timestamp": "2025-01-01", "value": 100},
            {"timestamp": "2025-02-01", "value": 150},
            {"timestamp": "2025-03-01", "value": 200},
        ],
        "unavailable_reason": None,
    }]

    result = generate_analytical_insights(
        _empty_descriptive_statistics(),
        _empty_correlations(),
        trends,
    )

    assert len(result) == 1
    assert result[0]["category"] == "trend"
    assert result[0]["evidence"]["absolute_change"] == 100
    assert result[0]["evidence"]["percentage_change"] == 100


def test_decreasing_trend_insight():
    trends = [{
        "status": "available",
        "time_column": "date",
        "value_column": "revenue",
        "direction": "decreasing",
        "observations": [
            {"timestamp": "2025-01-01", "value": 200},
            {"timestamp": "2025-02-01", "value": 100},
        ],
        "unavailable_reason": None,
    }]

    result = generate_analytical_insights(
        _empty_descriptive_statistics(),
        _empty_correlations(),
        trends,
    )

    assert len(result) == 1
    assert result[0]["evidence"]["absolute_change"] == -100
    assert result[0]["evidence"]["percentage_change"] == -50


def test_trend_with_zero_initial_value():
    trends = [{
        "status": "available",
        "time_column": "date",
        "value_column": "revenue",
        "direction": "increasing",
        "observations": [
            {"timestamp": "2025-01-01", "value": 0},
            {"timestamp": "2025-02-01", "value": 100},
        ],
        "unavailable_reason": None,
    }]

    result = generate_analytical_insights(
        _empty_descriptive_statistics(),
        _empty_correlations(),
        trends,
    )

    assert len(result) == 1
    assert result[0]["evidence"]["percentage_change"] is None


def test_stable_trend_is_ignored():
    trends = [{
        "status": "available",
        "time_column": "date",
        "value_column": "revenue",
        "direction": "stable",
        "observations": [
            {"timestamp": "2025-01-01", "value": 100},
            {"timestamp": "2025-02-01", "value": 100},
        ],
        "unavailable_reason": None,
    }]

    result = generate_analytical_insights(
        _empty_descriptive_statistics(),
        _empty_correlations(),
        trends,
    )

    assert result == []


def test_unavailable_trend_is_ignored():
    trends = [{
        "status": "insufficient_data",
        "time_column": "date",
        "value_column": "revenue",
        "direction": None,
        "observations": [],
        "unavailable_reason": "Insufficient data",
    }]

    result = generate_analytical_insights(
        _empty_descriptive_statistics(),
        _empty_correlations(),
        trends,
    )

    assert result == []


def test_multiple_insights_are_sorted_by_severity():
    descriptive = _empty_descriptive_statistics()

    descriptive["numeric_columns"]["salary"] = {
        "total_count": 100,
        "valid_count": 40,
        "missing_count": 60,
        "non_finite_count": 0,
        "skewness": 0.6,
    }

    result = generate_analytical_insights(
        descriptive,
        _empty_correlations(),
        [],
    )

    assert len(result) == 2
    assert result[0]["severity"] == "high"
    assert result[1]["severity"] == "medium"


def test_combined_insights_from_all_categories():
    descriptive = _empty_descriptive_statistics()

    descriptive["numeric_columns"]["revenue"] = {
        "total_count": 100,
        "valid_count": 70,
        "missing_count": 30,
        "non_finite_count": 0,
        "skewness": 1.5,
    }

    correlations = {
        "status": "available",
        "method": "pearson",
        "pairs": [{
            "column_1": "revenue",
            "column_2": "marketing",
            "coefficient": 0.9,
            "strength": "strong",
            "direction": "positive",
        }],
    }

    trends = [{
        "status": "available",
        "time_column": "date",
        "value_column": "revenue",
        "direction": "increasing",
        "observations": [
            {"timestamp": "2025-01-01", "value": 100},
            {"timestamp": "2025-02-01", "value": 200},
        ],
        "unavailable_reason": None,
    }]

    result = generate_analytical_insights(
        descriptive,
        correlations,
        trends,
    )

    categories = {insight["category"] for insight in result}

    assert categories == {
        "data_quality",
        "distribution",
        "relationship",
        "trend",
    }


def test_empty_inputs_return_empty_list():
    result = generate_analytical_insights(
        _empty_descriptive_statistics(),
        _empty_correlations(),
        [],
    )

    assert result == []


def test_missing_statistics_are_handled():
    descriptive = {
        "numeric_columns": {},
        "categorical_columns": {},
    }

    result = generate_analytical_insights(
        descriptive,
        {},
        [],
    )

    assert result == []