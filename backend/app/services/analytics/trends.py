
from typing import Any

import numpy as np
import pandas as pd
from pandas.api.types import (
    is_bool_dtype,
    is_complex_dtype,
    is_numeric_dtype,
)


def _prepare_time_series(
    dataframe: pd.DataFrame,
    time_column: str,
    value_column: str,
) -> pd.DataFrame:
    """Prepare valid time and numeric observations without modifying input."""

    time_values = pd.to_datetime(
        dataframe[time_column],
        errors="coerce",
        utc=True,
    )

    numeric_values = pd.to_numeric(
        dataframe[value_column],
        errors="coerce",
    )

    prepared = pd.DataFrame({
        "time": time_values,
        "value": numeric_values,
    })

    prepared["value"] = prepared["value"].replace(
        [np.inf, -np.inf],
        np.nan,
    )

    prepared = prepared.dropna(
        subset=["time", "value"]
    )

    prepared = prepared.sort_values(
        "time",
        kind="stable",
    )

    return prepared.reset_index(drop=True)


def _determine_direction(
    values: list[float],
) -> str:
    """Determine the overall direction of a numeric time series."""

    if len(values) < 2:
        return "unavailable"

    first_value = values[0]
    last_value = values[-1]

    scale = max(
        abs(first_value),
        abs(last_value),
        1.0,
    )

    tolerance = scale * 1e-9

    difference = last_value - first_value

    if abs(difference) <= tolerance:
        return "stable"

    return "increasing" if difference > 0 else "decreasing"


def analyze_trend(
    dataframe: pd.DataFrame,
    time_column: str,
    value_column: str,
) -> dict[str, Any]:
    """
    Analyze historical changes in a numeric value over time.

    Returns chronological observations with absolute and percentage
    changes. This function does not perform forecasting.
    """

    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError("dataframe must be a pandas DataFrame.")

    if not dataframe.columns.is_unique:
        raise ValueError(
            "Duplicate column names are not supported."
        )

    if time_column not in dataframe.columns:
        return {
            "status": "unavailable",
            "time_column": time_column,
            "value_column": value_column,
            "observations": [],
            "direction": None,
            "unavailable_reason": (
                f"Time column '{time_column}' was not found."
            ),
        }

    if value_column not in dataframe.columns:
        return {
            "status": "unavailable",
            "time_column": time_column,
            "value_column": value_column,
            "observations": [],
            "direction": None,
            "unavailable_reason": (
                f"Value column '{value_column}' was not found."
            ),
        }

    if time_column == value_column:
        return {
            "status": "not_applicable",
            "time_column": time_column,
            "value_column": value_column,
            "observations": [],
            "direction": None,
            "unavailable_reason": (
                "Time and value columns must be different."
            ),
        }

    value_series = dataframe[value_column]

    if (
        not is_numeric_dtype(value_series.dtype)
        or is_bool_dtype(value_series.dtype)
        or is_complex_dtype(value_series.dtype)
    ):
        return {
            "status": "not_applicable",
            "time_column": time_column,
            "value_column": value_column,
            "observations": [],
            "direction": None,
            "unavailable_reason": (
                "The selected value column must contain numeric data."
            ),
        }

    prepared = _prepare_time_series(
        dataframe,
        time_column,
        value_column,
    )

    if len(prepared) < 2:
        return {
            "status": "insufficient_data",
            "time_column": time_column,
            "value_column": value_column,
            "observations": [],
            "direction": None,
            "unavailable_reason": (
                "At least two valid time-value observations are required."
            ),
        }

    # Aggregate duplicate timestamps using their mean.
    prepared = (
        prepared.groupby("time", as_index=False)["value"]
        .mean()
        .sort_values("time", kind="stable")
        .reset_index(drop=True)
    )

    if len(prepared) < 2:
        return {
            "status": "insufficient_data",
            "time_column": time_column,
            "value_column": value_column,
            "observations": [],
            "direction": None,
            "unavailable_reason": (
                "At least two distinct timestamps are required."
            ),
        }

    observations: list[dict[str, Any]] = []
    values = prepared["value"].astype(float).tolist()

    for index, row in prepared.iterrows():
        current_value = float(row["value"])

        if index == 0:
            absolute_change = None
            percentage_change = None
        else:
            previous_value = values[index - 1]

            absolute_change = current_value - previous_value

            if previous_value == 0:
                percentage_change = None
            else:
                percentage_change = (
                    absolute_change / abs(previous_value)
                ) * 100

        observations.append({
            "timestamp": row["time"].isoformat(),
            "value": current_value,
            "absolute_change": (
                float(absolute_change)
                if absolute_change is not None
                else None
            ),
            "percentage_change": (
                float(percentage_change)
                if percentage_change is not None
                else None
            ),
        })

    direction = _determine_direction(values)

    return {
        "status": "available",
        "time_column": time_column,
        "value_column": value_column,
        "observations": observations,
        "direction": direction,
        "unavailable_reason": None,
    }