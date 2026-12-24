
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from pandas.api.types import (
    is_bool_dtype,
    is_complex_dtype,
    is_datetime64_any_dtype,
    is_numeric_dtype,
    is_object_dtype,
    is_string_dtype,
)


MAX_HISTOGRAM_BINS = 20
MAX_CATEGORICAL_VALUES = 20
IQR_MULTIPLIER = 1.5


def _numeric_distribution(
    series: pd.Series,
    column_name: str,
) -> dict[str, Any]:
    """Generate a histogram and IQR outlier count for a numeric column."""
    numeric_values = pd.to_numeric(series, errors="coerce")

    values = numeric_values.to_numpy(
        dtype="float64",
        na_value=np.nan,
    )

    finite_values = values[np.isfinite(values)]
    valid_count = len(finite_values)

    result = {
        "status": "insufficient_data",
        "column_name": column_name,
        "bin_edges": [],
        "frequencies": [],
        "outlier_count": 0,
        "unavailable_reason": None,
    }

    if valid_count == 0:
        result["unavailable_reason"] = (
            "No finite numeric observations are available."
        )
        return result

    minimum = float(np.min(finite_values))
    maximum = float(np.max(finite_values))

    # Constant columns need a non-zero histogram range.
    if minimum == maximum:
        bin_edges = [minimum - 0.5, maximum + 0.5]
        frequencies = [valid_count]
    else:
        number_of_bins = min(
            MAX_HISTOGRAM_BINS,
            max(1, int(np.ceil(np.sqrt(valid_count)))),
        )

        frequencies_array, edges_array = np.histogram(
            finite_values,
            bins=number_of_bins,
        )

        bin_edges = [
            float(edge) for edge in edges_array.tolist()
        ]
        frequencies = [
            int(frequency)
            for frequency in frequencies_array.tolist()
        ]

    # Calculate outliers using the standard IQR rule.
    q1 = float(np.percentile(finite_values, 25))
    q3 = float(np.percentile(finite_values, 75))
    iqr = q3 - q1

    lower_bound = q1 - (IQR_MULTIPLIER * iqr)
    upper_bound = q3 + (IQR_MULTIPLIER * iqr)

    outlier_count = int(
        np.sum(
            (finite_values < lower_bound)
            | (finite_values > upper_bound)
        )
    )

    result.update({
        "status": "available",
        "bin_edges": bin_edges,
        "frequencies": frequencies,
        "outlier_count": outlier_count,
    })

    return result


def _categorical_distribution(
    series: pd.Series,
    column_name: str,
) -> dict[str, Any]:
    """Generate category frequencies and percentages."""
    frequencies = series.value_counts(dropna=True)

    total_categories = int(len(frequencies))
    valid_count = int(frequencies.sum())

    result = {
        "status": "insufficient_data",
        "column_name": column_name,
        "categories": [],
        "total_categories": total_categories,
        "unavailable_reason": None,
    }

    if valid_count == 0:
        result["unavailable_reason"] = (
            "No non-missing categorical observations are available."
        )
        return result

    categories = []

    for value, count in frequencies.head(
        MAX_CATEGORICAL_VALUES
    ).items():
        count = int(count)

        categories.append({
            "value": str(value),
            "count": count,
            "percentage": float(
                (count / valid_count) * 100
            ),
        })

    result.update({
        "status": "available",
        "categories": categories,
    })

    return result


def calculate_distributions(
    dataframe: pd.DataFrame,
) -> dict[str, Any]:
    """
    Calculate numeric and categorical distributions.

    Numeric columns receive histogram bins and IQR-based outlier counts.
    Categorical columns receive frequency distributions.

    Boolean columns are treated as categorical.
    Datetime columns are excluded for separate time-based analysis.
    Missing and infinite numeric values are excluded from histograms.

    The input DataFrame is never modified.
    """
    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError(
            "Input must be a pandas DataFrame."
        )

    if dataframe.columns.has_duplicates:
        raise ValueError(
            "Duplicate column names are not supported by distribution analysis."
        )

    numeric_distributions = []
    categorical_distributions = []

    for column_name in dataframe.columns:
        series = dataframe[column_name]
        column_key = str(column_name)

        if is_datetime64_any_dtype(series.dtype):
            continue

        if is_bool_dtype(series.dtype):
            categorical_distributions.append(
                _categorical_distribution(
                    series,
                    column_key,
                )
            )
            continue

        if (
            is_numeric_dtype(series.dtype)
            and not is_complex_dtype(series.dtype)
        ):
            numeric_distributions.append(
                _numeric_distribution(
                    series,
                    column_key,
                )
            )
            continue

        if (
            is_object_dtype(series.dtype)
            or isinstance(series.dtype, pd.CategoricalDtype)
            or is_string_dtype(series.dtype)
        ):
            categorical_distributions.append(
                _categorical_distribution(
                    series,
                    column_key,
                )
            )

    return {
        "numeric": numeric_distributions,
        "categorical": categorical_distributions,
    }