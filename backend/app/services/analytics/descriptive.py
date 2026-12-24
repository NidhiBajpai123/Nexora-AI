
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


MAX_CATEGORICAL_VALUES = 20


def _to_python_scalar(value: Any) -> Any:
    """Convert NumPy and Pandas scalars into JSON-friendly Python values."""
    if value is None or value is pd.NA or value is pd.NaT:
        return None

    if isinstance(value, pd.Timestamp):
        return value.isoformat()

    if isinstance(value, np.generic):
        value = value.item()

    if isinstance(value, float) and not np.isfinite(value):
        return None

    return value


def _numeric_statistics(series: pd.Series) -> dict[str, Any]:
    """Calculate statistics using finite numeric observations only."""
    numeric_values = pd.to_numeric(series, errors="coerce")

    values = numeric_values.to_numpy(
        dtype="float64",
        na_value=np.nan,
    )

    finite_mask = np.isfinite(values)
    finite_values = values[finite_mask]

    finite_series = pd.Series(
        finite_values,
        dtype="float64",
    )

    valid_count = len(finite_values)

    result: dict[str, Any] = {
        "data_type": str(series.dtype),
        "total_count": len(series),
        "valid_count": valid_count,
        "missing_count": int(series.isna().sum()),
        "non_finite_count": int(np.isinf(values).sum()),
        "mean": None,
        "median": None,
        "mode": [],
        "minimum": None,
        "maximum": None,
        "range": None,
        "variance": None,
        "standard_deviation": None,
        "skewness": None,
        "kurtosis": None,
        "quartiles": {
            "q1": None,
            "q2": None,
            "q3": None,
        },
    }

    if valid_count == 0:
        return result

    minimum = float(finite_series.min())
    maximum = float(finite_series.max())

    result.update({
        "mean": float(finite_series.mean()),
        "median": float(finite_series.median()),
        "mode": [
            float(value)
            for value in finite_series.mode().tolist()
        ],
        "minimum": minimum,
        "maximum": maximum,
        "range": maximum - minimum,
        "quartiles": {
            "q1": float(finite_series.quantile(0.25)),
            "q2": float(finite_series.quantile(0.50)),
            "q3": float(finite_series.quantile(0.75)),
        },
    })

    if valid_count >= 2:
        variance = finite_series.var(ddof=1)
        standard_deviation = finite_series.std(ddof=1)

        result["variance"] = (
            float(variance) if pd.notna(variance) else None
        )
        result["standard_deviation"] = (
            float(standard_deviation)
            if pd.notna(standard_deviation)
            else None
        )

    if valid_count >= 3:
        skewness = finite_series.skew()
        result["skewness"] = (
            float(skewness) if pd.notna(skewness) else None
        )

    if valid_count >= 4:
        kurtosis = finite_series.kurt()
        result["kurtosis"] = (
            float(kurtosis) if pd.notna(kurtosis) else None
        )

    return result


def _categorical_statistics(series: pd.Series) -> dict[str, Any]:
    """Calculate frequency and dominant-category statistics."""
    frequencies = series.value_counts(dropna=True)

    total_non_missing = int(frequencies.sum())
    total_categories = int(len(frequencies))

    categories = []

    for value, count in frequencies.head(
        MAX_CATEGORICAL_VALUES
    ).items():
        count = int(count)

        percentage = (
            (count / total_non_missing) * 100
            if total_non_missing > 0
            else 0.0
        )

        categories.append({
            "value": _to_python_scalar(value),
            "count": count,
            "percentage": float(percentage),
        })

    dominant_category = None

    if not frequencies.empty:
        dominant_category = _to_python_scalar(
            frequencies.index[0]
        )

    return {
        "data_type": str(series.dtype),
        "total_count": len(series),
        "valid_count": total_non_missing,
        "missing_count": int(series.isna().sum()),
        "unique_values": total_categories,
        "dominant_category": dominant_category,
        "categories": categories,
        "omitted_categories": max(
            0,
            total_categories - MAX_CATEGORICAL_VALUES,
        ),
    }


def calculate_descriptive_statistics(
    dataframe: pd.DataFrame,
) -> dict[str, Any]:
    """
    Generate descriptive statistics for numeric and categorical columns.

    Numeric statistics exclude missing and infinite values.
    Boolean columns are treated as categorical.
    Datetime columns are handled by the time-based analytics module.

    The original DataFrame is never modified.
    """
    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError(
            "Input must be a pandas DataFrame."
        )

    if dataframe.columns.has_duplicates:
        raise ValueError(
            "Duplicate column names are not supported by descriptive analytics."
        )

    numeric_columns: dict[str, dict[str, Any]] = {}
    categorical_columns: dict[str, dict[str, Any]] = {}

    for column_name in dataframe.columns:
        series = dataframe[column_name]
        column_key = str(column_name)

        if is_datetime64_any_dtype(series.dtype):
            continue

        if is_bool_dtype(series.dtype):
            categorical_columns[column_key] = (
                _categorical_statistics(series)
            )
            continue

        if (
            is_numeric_dtype(series.dtype)
            and not is_complex_dtype(series.dtype)
        ):
            numeric_columns[column_key] = (
                _numeric_statistics(series)
            )
            continue

        if (
            is_object_dtype(series.dtype)
            or isinstance(series.dtype, pd.CategoricalDtype)
            or is_string_dtype(series.dtype)
        ):
            categorical_columns[column_key] = (
                _categorical_statistics(series)
            )

    has_supported_columns = bool(
        numeric_columns or categorical_columns
    )

    if not has_supported_columns:
        status = "not_applicable"
        reason = (
            "No supported numeric or categorical columns were found."
        )
    elif len(dataframe) == 0:
        status = "insufficient_data"
        reason = "The dataset contains no rows."
    else:
        status = "available"
        reason = None

    return {
        "status": status,
        "numeric_columns": numeric_columns,
        "categorical_columns": categorical_columns,
        "unavailable_reason": reason,
    }