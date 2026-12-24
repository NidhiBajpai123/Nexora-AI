
from typing import Any, Literal

import numpy as np
import pandas as pd
from pandas.api.types import (
    is_bool_dtype,
    is_complex_dtype,
    is_numeric_dtype,
)


CorrelationMethod = Literal["pearson", "spearman"]


def _prepare_numeric_columns(
    dataframe: pd.DataFrame,
) -> dict[str, np.ndarray]:
    """Extract numeric columns as independent, writable float arrays."""
    numeric_columns: dict[str, np.ndarray] = {}

    for column in dataframe.columns:
        series = dataframe[column]

        if (
            not is_numeric_dtype(series.dtype)
            or is_bool_dtype(series.dtype)
            or is_complex_dtype(series.dtype)
        ):
            continue

        values = pd.to_numeric(
            series,
            errors="coerce",
        ).to_numpy(
            dtype="float64",
            na_value=np.nan,
        ).copy()

        values[~np.isfinite(values)] = np.nan
        numeric_columns[column] = values

    return numeric_columns


def _calculate_pair_correlation(
    first: np.ndarray,
    second: np.ndarray,
    method: CorrelationMethod,
) -> float | None:
    """Calculate correlation using pairwise complete finite observations."""
    valid_mask = np.isfinite(first) & np.isfinite(second)

    first_values = first[valid_mask]
    second_values = second[valid_mask]

    if len(first_values) < 3:
        return None

    if np.ptp(first_values) == 0 or np.ptp(second_values) == 0:
        return None

    coefficient = pd.Series(first_values).corr(
        pd.Series(second_values),
        method=method,
    )

    if pd.isna(coefficient) or not np.isfinite(coefficient):
        return None

    return float(coefficient)


def _get_correlation_strength(
    coefficient: float | None,
) -> str:
    if coefficient is None:
        return "none"

    absolute_value = abs(coefficient)

    if absolute_value < 0.3:
        return "weak"

    if absolute_value < 0.7:
        return "moderate"

    return "strong"


def _get_correlation_direction(
    coefficient: float | None,
) -> str:
    if coefficient is None or coefficient == 0:
        return "none"

    return "positive" if coefficient > 0 else "negative"


def calculate_correlations(
    dataframe: pd.DataFrame,
    method: CorrelationMethod = "pearson",
) -> dict[str, Any]:
    """
    Calculate pairwise correlations between numeric columns.

    Supports Pearson and Spearman correlation.
    Missing and infinite values are excluded pairwise.
    Boolean, complex, and non-numeric columns are ignored.
    The original DataFrame is never modified.
    """
    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError("dataframe must be a pandas DataFrame.")

    if method not in ("pearson", "spearman"):
        raise ValueError(
            "method must be either 'pearson' or 'spearman'."
        )

    if not dataframe.columns.is_unique:
        raise ValueError(
            "Duplicate column names are not supported."
        )

    numeric_columns = _prepare_numeric_columns(dataframe)
    column_names = list(numeric_columns.keys())

    if not column_names:
        return {
            "status": "not_applicable",
            "reason": "No numeric columns are available for correlation analysis.",
            "method": method,
            "columns": [],
            "matrix": {},
            "pairs": [],
        }

    matrix: dict[str, dict[str, float | None]] = {
        column: {} for column in column_names
    }

    for column in column_names:
        values = numeric_columns[column]
        valid_values = values[np.isfinite(values)]

        if len(valid_values) >= 3 and np.ptp(valid_values) > 0:
            matrix[column][column] = 1.0
        else:
            matrix[column][column] = None

    pairs: list[dict[str, Any]] = []

    for first_index, first_column in enumerate(column_names):
        for second_column in column_names[first_index + 1:]:
            coefficient = _calculate_pair_correlation(
                numeric_columns[first_column],
                numeric_columns[second_column],
                method,
            )

            matrix[first_column][second_column] = coefficient
            matrix[second_column][first_column] = coefficient

            # Include only valid correlations in the pairs list.
            if coefficient is None:
                continue

            pairs.append({
                "column_1": first_column,
                "column_2": second_column,
                "coefficient": coefficient,
                "strength": _get_correlation_strength(coefficient),
                "direction": _get_correlation_direction(coefficient),
            })

    if len(column_names) < 2 or not pairs:
        status = "insufficient_data"
        reason = (
            "At least two numeric columns with sufficient valid "
            "observations and variation are required."
        )
    else:
        status = "available"
        reason = None

    return {
        "status": status,
        "reason": reason,
        "method": method,
        "columns": column_names,
        "matrix": matrix,
        "pairs": pairs,
    }