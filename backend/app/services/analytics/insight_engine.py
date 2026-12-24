
from typing import Any

from backend.app.services.analytics.schemas import (
    AnalyticalInsight,
    create_analytical_insight,
)


MISSING_VALUE_MEDIUM_THRESHOLD = 20.0
MISSING_VALUE_HIGH_THRESHOLD = 50.0

NON_FINITE_MEDIUM_THRESHOLD = 5.0
NON_FINITE_HIGH_THRESHOLD = 20.0

SKEWNESS_MEDIUM_THRESHOLD = 0.5
SKEWNESS_HIGH_THRESHOLD = 1.0


def _calculate_percentage(
    count: int,
    total: int,
) -> float:
    if total <= 0:
        return 0.0

    return (count / total) * 100


def _get_data_quality_severity(
    percentage: float,
    high_threshold: float,
) -> str:
    if percentage >= high_threshold:
        return "high"

    return "medium"


def _get_confidence(sample_size: int) -> str:
    if sample_size >= 30:
        return "high"

    if sample_size >= 10:
        return "medium"

    return "low"


def _generate_missing_value_insights(
    descriptive_statistics: dict[str, Any],
) -> list[AnalyticalInsight]:
    """Identify columns with significant missing values."""

    insights: list[AnalyticalInsight] = []

    column_groups = (
        descriptive_statistics.get("numeric_columns", {}),
        descriptive_statistics.get("categorical_columns", {}),
    )

    for columns in column_groups:
        for column_name, statistics in columns.items():
            total_count = statistics.get("total_count", 0)
            missing_count = statistics.get("missing_count", 0)

            if not isinstance(total_count, int) or total_count <= 0:
                continue

            if not isinstance(missing_count, int) or missing_count <= 0:
                continue

            percentage = _calculate_percentage(
                missing_count,
                total_count,
            )

            if percentage < MISSING_VALUE_MEDIUM_THRESHOLD:
                continue

            severity = _get_data_quality_severity(
                percentage,
                MISSING_VALUE_HIGH_THRESHOLD,
            )

            insights.append(
                create_analytical_insight(
                    insight_id=f"missing_values_{column_name}",
                    category="data_quality",
                    severity=severity,
                    title=f"Missing values detected in {column_name}",
                    description=(
                        f"Column '{column_name}' contains "
                        f"{missing_count} missing values "
                        f"({percentage:.2f}% of its observations)."
                    ),
                    affected_columns=[column_name],
                    evidence={
                        "missing_count": missing_count,
                        "total_count": total_count,
                        "missing_percentage": round(percentage, 2),
                    },
                    suggested_action=(
                        "Investigate why values are missing. "
                        "Consider an appropriate imputation strategy "
                        "or removing affected records when justified."
                    ),
                    confidence=_get_confidence(total_count),
                )
            )

    return insights


def _generate_non_finite_insights(
    descriptive_statistics: dict[str, Any],
) -> list[AnalyticalInsight]:
    """Identify numeric columns containing infinite values."""

    insights: list[AnalyticalInsight] = []

    numeric_columns = descriptive_statistics.get(
        "numeric_columns",
        {},
    )

    for column_name, statistics in numeric_columns.items():
        total_count = statistics.get("total_count", 0)
        non_finite_count = statistics.get("non_finite_count", 0)

        if not isinstance(total_count, int) or total_count <= 0:
            continue

        if (
            not isinstance(non_finite_count, int)
            or non_finite_count <= 0
        ):
            continue

        percentage = _calculate_percentage(
            non_finite_count,
            total_count,
        )

        if percentage < NON_FINITE_MEDIUM_THRESHOLD:
            continue

        severity = _get_data_quality_severity(
            percentage,
            NON_FINITE_HIGH_THRESHOLD,
        )

        insights.append(
            create_analytical_insight(
                insight_id=f"non_finite_values_{column_name}",
                category="data_quality",
                severity=severity,
                title=f"Non-finite values detected in {column_name}",
                description=(
                    f"Column '{column_name}' contains "
                    f"{non_finite_count} infinite values "
                    f"({percentage:.2f}% of its observations)."
                ),
                affected_columns=[column_name],
                evidence={
                    "non_finite_count": non_finite_count,
                    "total_count": total_count,
                    "non_finite_percentage": round(percentage, 2),
                },
                suggested_action=(
                    "Investigate the calculations or data sources "
                    "producing infinite values and replace or handle "
                    "them using a domain-appropriate strategy."
                ),
                confidence=_get_confidence(total_count),
            )
        )

    return insights


def _generate_skewness_insights(
    descriptive_statistics: dict[str, Any],
) -> list[AnalyticalInsight]:
    """Identify significantly skewed numeric distributions."""

    insights: list[AnalyticalInsight] = []

    numeric_columns = descriptive_statistics.get(
        "numeric_columns",
        {},
    )

    for column_name, statistics in numeric_columns.items():
        skewness = statistics.get("skewness")
        valid_count = statistics.get("valid_count", 0)

        if skewness is None:
            continue

        if not isinstance(skewness, (int, float)):
            continue

        if valid_count < 3:
            continue

        absolute_skewness = abs(skewness)

        if absolute_skewness < SKEWNESS_MEDIUM_THRESHOLD:
            continue

        direction = (
            "positively skewed"
            if skewness > 0
            else "negatively skewed"
        )

        severity = (
            "high"
            if absolute_skewness >= SKEWNESS_HIGH_THRESHOLD
            else "medium"
        )

        insights.append(
            create_analytical_insight(
                insight_id=f"skewness_{column_name}",
                category="distribution",
                severity=severity,
                title=f"Skewed distribution detected in {column_name}",
                description=(
                    f"Column '{column_name}' has a "
                    f"{direction} distribution with a skewness "
                    f"coefficient of {skewness:.3f}."
                ),
                affected_columns=[column_name],
                evidence={
                    "skewness": float(skewness),
                    "absolute_skewness": float(absolute_skewness),
                    "valid_count": valid_count,
                    "direction": direction,
                },
                suggested_action=(
                    "Investigate the distribution and potential "
                    "extreme values. Consider a suitable transformation "
                    "if it improves the intended analysis or model."
                ),
                confidence=_get_confidence(valid_count),
            )
        )

    return insights


def _generate_correlation_insights(
    correlation_results: dict[str, Any],
) -> list[AnalyticalInsight]:
    """Identify strong relationships between numeric columns."""

    insights: list[AnalyticalInsight] = []

    if correlation_results.get("status") != "available":
        return insights

    pairs = correlation_results.get("pairs", [])

    for pair in pairs:
        coefficient = pair.get("coefficient")

        if coefficient is None:
            continue

        strength = pair.get("strength")
        direction = pair.get("direction")

        if strength != "strong":
            continue

        first_column = pair.get("column_1")
        second_column = pair.get("column_2")

        if not first_column or not second_column:
            continue

        if direction not in ("positive", "negative"):
            continue

        insights.append(
            create_analytical_insight(
                insight_id=(
                    f"strong_correlation_{first_column}_{second_column}"
                ),
                category="relationship",
                severity="medium",
                title=(
                    f"Strong {direction} correlation between "
                    f"{first_column} and {second_column}"
                ),
                description=(
                    f"Columns '{first_column}' and '{second_column}' "
                    f"have a strong {direction} correlation "
                    f"(coefficient: {coefficient:.3f}). "
                    "Correlation does not establish causation."
                ),
                affected_columns=[
                    first_column,
                    second_column,
                ],
                evidence={
                    "column_1": first_column,
                    "column_2": second_column,
                    "coefficient": float(coefficient),
                    "strength": strength,
                    "direction": direction,
                    "method": correlation_results.get("method"),
                },
                suggested_action=(
                    "Investigate the relationship using domain "
                    "knowledge and additional analysis. Do not "
                    "assume that one variable causes the other."
                ),
                confidence="medium",
            )
        )

    return insights


def _generate_trend_insights(
    trends: list[dict[str, Any]],
) -> list[AnalyticalInsight]:
    """Identify meaningful increasing and decreasing historical trends."""

    insights: list[AnalyticalInsight] = []

    for trend in trends:
        if trend.get("status") != "available":
            continue

        direction = trend.get("direction")

        if direction not in ("increasing", "decreasing"):
            continue

        time_column = trend.get("time_column")
        value_column = trend.get("value_column")
        observations = trend.get("observations", [])

        if not time_column or not value_column:
            continue

        if len(observations) < 2:
            continue

        first_observation = observations[0]
        last_observation = observations[-1]

        first_value = first_observation.get("value")
        last_value = last_observation.get("value")

        if first_value is None or last_value is None:
            continue

        try:
            first_value = float(first_value)
            last_value = float(last_value)
        except (TypeError, ValueError):
            continue

        if not (
            float("-inf") < first_value < float("inf")
            and float("-inf") < last_value < float("inf")
        ):
            continue

        absolute_change = last_value - first_value

        percentage_change = (
            (absolute_change / abs(first_value)) * 100
            if first_value != 0
            else None
        )

        percentage_text = (
            f"{percentage_change:.2f}%"
            if percentage_change is not None
            else "undefined because the initial value is zero"
        )

        insights.append(
            create_analytical_insight(
                insight_id=f"trend_{direction}_{value_column}",
                category="trend",
                severity="medium",
                title=(
                    f"Historical {direction} trend in {value_column}"
                ),
                description=(
                    f"'{value_column}' shows an overall {direction} "
                    f"pattern across {len(observations)} observations. "
                    f"The absolute change is {absolute_change:.3f}; "
                    f"the percentage change is {percentage_text}."
                ),
                affected_columns=[
                    time_column,
                    value_column,
                ],
                evidence={
                    "direction": direction,
                    "observation_count": len(observations),
                    "first_timestamp": first_observation.get("timestamp"),
                    "last_timestamp": last_observation.get("timestamp"),
                    "first_value": first_value,
                    "last_value": last_value,
                    "absolute_change": absolute_change,
                    "percentage_change": percentage_change,
                },
                suggested_action=(
                    "Investigate the factors associated with this "
                    "historical movement and compare it with relevant "
                    "business events or operational changes. "
                    "This observation is not a forecast."
                ),
                confidence=_get_confidence(len(observations)),
            )
        )

    return insights


def generate_analytical_insights(
    descriptive_statistics: dict[str, Any],
    correlation_results: dict[str, Any],
    trends: list[dict[str, Any]],
) -> list[AnalyticalInsight]:
    """
    Generate evidence-backed insights from completed analytical results.

    This rule-based engine does not recalculate statistics, modify
    source data, or generate predictions.
    """

    insights: list[AnalyticalInsight] = []

    insights.extend(
        _generate_missing_value_insights(
            descriptive_statistics
        )
    )

    insights.extend(
        _generate_non_finite_insights(
            descriptive_statistics
        )
    )

    insights.extend(
        _generate_skewness_insights(
            descriptive_statistics
        )
    )

    insights.extend(
        _generate_correlation_insights(
            correlation_results
        )
    )

    insights.extend(
        _generate_trend_insights(trends)
    )

    severity_order = {
        "high": 0,
        "medium": 1,
        "low": 2,
    }

    insights.sort(
        key=lambda insight: (
            severity_order.get(insight["severity"], 3),
            insight["insight_id"],
        )
    )

    return insights