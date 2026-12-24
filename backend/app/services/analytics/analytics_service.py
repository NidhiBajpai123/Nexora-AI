
from typing import Any

import pandas as pd

from backend.app.services.analytics.correlations import (
    calculate_correlations,
)
from backend.app.services.analytics.descriptive import (
    calculate_descriptive_statistics,
)
from backend.app.services.analytics.distributions import (
    calculate_distributions,
)
from backend.app.services.analytics.insight_engine import (
    generate_analytical_insights,
)
from backend.app.services.analytics.trends import analyze_trend
from backend.app.services.data_processing.profiler import profile_dataset


ANALYSIS_VERSION = "1.0.0"


def _is_numeric_column(series: pd.Series) -> bool:
    """Return whether a column has a supported numeric dtype."""
    return (
        pd.api.types.is_numeric_dtype(series)
        and not pd.api.types.is_bool_dtype(series)
        and not pd.api.types.is_complex_dtype(series)
    )


def _detect_datetime_columns(dataframe: pd.DataFrame) -> list[str]:
    """
    Detect native datetime and sufficiently consistent date-string columns.

    Text columns are considered datetime only when at least 80% of their
    non-null values can be parsed and at least two distinct timestamps
    are available.
    """
    detected_columns = []

    for position, column in enumerate(dataframe.columns):
        series = dataframe.iloc[:, position]
        column_name = str(column)

        if pd.api.types.is_datetime64_any_dtype(series):
            detected_columns.append(column_name)
            continue

        is_text_column = (
            pd.api.types.is_object_dtype(series)
            or pd.api.types.is_string_dtype(series)
        )

        if not is_text_column:
            continue

        non_null_values = series.dropna()

        if len(non_null_values) < 2:
            continue

        try:
            parsed_values = pd.to_datetime(
                non_null_values,
                errors="coerce",
                utc=True,
                format="mixed",
            )
        except (TypeError, ValueError, OverflowError):
            continue

        valid_count = int(parsed_values.notna().sum())
        valid_ratio = valid_count / len(non_null_values)

        if (
            valid_ratio >= 0.80
            and parsed_values.nunique(dropna=True) >= 2
        ):
            detected_columns.append(column_name)

    return detected_columns


def _build_distribution_dataframe(
    dataframe: pd.DataFrame,
    datetime_columns: list[str],
) -> pd.DataFrame:
    """
    Create a separate DataFrame for distribution analysis.

    Detected date strings are converted to datetime so that the
    distribution engine excludes them from categorical analysis.

    The original DataFrame is never modified.
    """
    analysis_dataframe = dataframe.copy(deep=True)

    for column_name in datetime_columns:
        if not pd.api.types.is_datetime64_any_dtype(
            analysis_dataframe[column_name]
        ):
            analysis_dataframe[column_name] = pd.to_datetime(
                analysis_dataframe[column_name],
                errors="coerce",
                utc=True,
                format="mixed",
            )

    return analysis_dataframe


def _build_dataset_summary(
    dataframe: pd.DataFrame,
    profile: dict[str, Any],
    datetime_columns: list[str],
) -> dict[str, int]:
    """Build the dataset summary using the existing profiler result."""
    numeric_count = 0
    datetime_names = set(datetime_columns)
    categorical_count = 0

    for position, column in enumerate(dataframe.columns):
        series = dataframe.iloc[:, position]
        column_name = str(column)

        if column_name in datetime_names:
            continue

        if _is_numeric_column(series):
            numeric_count += 1
        else:
            categorical_count += 1

    return {
        "total_rows": profile["total_rows"],
        "total_columns": profile["total_columns"],
        "numeric_columns": numeric_count,
        "categorical_columns": categorical_count,
        "datetime_columns": len(datetime_columns),
        "duplicate_rows": profile["duplicate_rows"],
    }


def _determine_metadata_status(
    descriptive: dict[str, Any],
    distributions: dict[str, Any],
    correlations: dict[str, Any],
    trends: list[dict[str, Any]],
) -> str:
    """Determine the overall analysis status from completed sections."""
    section_statuses = [
        descriptive["status"],
        correlations["status"],
    ]

    section_statuses.extend(
        item["status"]
        for item in distributions["numeric"]
    )

    section_statuses.extend(
        item["status"]
        for item in distributions["categorical"]
    )

    section_statuses.extend(
        item["status"]
        for item in trends
    )

    if "available" in section_statuses:
        return "available"

    if "insufficient_data" in section_statuses:
        return "insufficient_data"

    return "not_applicable"


def run_exploratory_data_analysis(
    dataframe: pd.DataFrame,
    correlation_method: str = "pearson",
) -> dict[str, Any]:
    """
    Run the complete exploratory data analysis pipeline.

    The original DataFrame is never modified.

    Returns:
        A structured EDA result containing:
        - Dataset summary
        - Descriptive statistics
        - Numeric and categorical distributions
        - Correlation analysis
        - Time-series trends
        - Analytical insights
        - Analysis metadata
    """
    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError("Expected a pandas DataFrame.")

    if len(dataframe.columns) == 0:
        raise ValueError("Cannot analyse a dataset without columns.")

    if not dataframe.columns.is_unique:
        raise ValueError(
            "Duplicate column names are not supported by the analytics engine."
        )

    if correlation_method not in {"pearson", "spearman"}:
        raise ValueError(
            "correlation_method must be 'pearson' or 'spearman'."
        )

    # 1. Reuse the existing structural profiler.
    profile = profile_dataset(dataframe)

    # 2. Detect datetime columns and build the dataset summary.
    datetime_columns = _detect_datetime_columns(dataframe)

    dataset_summary = _build_dataset_summary(
        dataframe,
        profile,
        datetime_columns,
    )

    numeric_columns = [
        str(column)
        for position, column in enumerate(dataframe.columns)
        if _is_numeric_column(dataframe.iloc[:, position])
    ]

    # 3. Descriptive statistics.
    descriptive_statistics = calculate_descriptive_statistics(
        dataframe
    )

    # 4. Numeric and categorical distributions.
    # Use a separate copy to exclude detected date strings.
    distribution_dataframe = _build_distribution_dataframe(
        dataframe,
        datetime_columns,
    )

    distributions = calculate_distributions(
        distribution_dataframe
    )

    # 5. Correlation analysis.
    correlations = calculate_correlations(
        dataframe,
        method=correlation_method,
    )

    # 6. Trend analysis.
    trends = []
    warnings = []

    if not datetime_columns:
        warnings.append(
            "No suitable datetime column was detected. "
            "Time-series trend analysis was skipped."
        )

    elif not numeric_columns:
        warnings.append(
            "No suitable numeric columns were detected. "
            "Time-series trend analysis was skipped."
        )

    else:
        selected_time_column = datetime_columns[0]

        if len(datetime_columns) > 1:
            warnings.append(
                "Multiple datetime columns were detected. "
                f"Trend analysis used '{selected_time_column}' only."
            )

        for value_column in numeric_columns:
            trend_result = analyze_trend(
                dataframe,
                time_column=selected_time_column,
                value_column=value_column,
            )

            trends.append(trend_result)

            if trend_result["status"] != "available":
                warnings.append(
                    f"Trend analysis for '{value_column}' was "
                    f"{trend_result['status']}: "
                    f"{trend_result.get('unavailable_reason') or 'No further details were provided.'}"
                )

    # 7. Generate insights from verified analytical results.
    insights = generate_analytical_insights(
        descriptive_statistics=descriptive_statistics,
        correlation_results=correlations,
        trends=trends,
    )

    # 8. Build metadata and warnings.
    if descriptive_statistics["status"] != "available":
        warnings.append(
            "Descriptive statistics are not fully available: "
            f"{descriptive_statistics.get('unavailable_reason') or 'No further details were provided.'}"
        )

    if correlations["status"] != "available":
        correlation_reason = (
            correlations.get("reason")
            or correlations.get("unavailable_reason")
            or "No further details were provided."
        )

        warnings.append(
            "Correlation analysis is not fully available: "
            f"{correlation_reason}"
        )

    methods_used = [
        "pandas_descriptive_statistics",
        "histogram_distribution_analysis",
        "categorical_frequency_analysis",
        f"{correlation_method}_correlation",
    ]

    if trends:
        methods_used.append("chronological_trend_analysis")

    metadata = {
        "status": _determine_metadata_status(
            descriptive=descriptive_statistics,
            distributions=distributions,
            correlations=correlations,
            trends=trends,
        ),
        "warnings": warnings,
        "methods_used": methods_used,
        "analysis_version": ANALYSIS_VERSION,
    }

    return {
        "dataset_summary": dataset_summary,
        "descriptive_statistics": descriptive_statistics,
        "distributions": distributions,
        "correlations": correlations,
        "trends": trends,
        "insights": insights,
        "metadata": metadata,
    }