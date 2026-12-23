
import pandas as pd


def assess_data_quality(dataframe: pd.DataFrame) -> dict:
    """Assess dataset quality across measurable quality dimensions."""

    if dataframe.empty and len(dataframe.columns) == 0:
        raise ValueError("Cannot assess an empty dataset.")

    total_rows = len(dataframe)
    total_columns = len(dataframe.columns)
    total_cells = total_rows * total_columns

    missing_cells = int(dataframe.isna().sum().sum())
    duplicate_rows = int(dataframe.duplicated().sum())

    constant_columns = []
    high_missing_columns = []

    for position, column in enumerate(dataframe.columns):
        column_data = dataframe.iloc[:, position]
        column_name = str(column)

        if column_data.nunique(dropna=True) <= 1:
            constant_columns.append(column_name)

        missing_column_percentage = (
            float(column_data.isna().mean() * 100)
            if total_rows > 0
            else 0.0
        )

        if missing_column_percentage > 50:
            high_missing_columns.append(column_name)

    missing_percentage = (
        (missing_cells / total_cells) * 100
        if total_cells > 0
        else 0.0
    )

    duplicate_percentage = (
        (duplicate_rows / total_rows) * 100
        if total_rows > 0
        else 0.0
    )

    # Calculate scores using unrounded percentages.
    completeness_raw = (
        100.0 - missing_percentage
        if total_cells > 0
        else None
    )

    uniqueness_raw = (
        100.0 - duplicate_percentage
        if total_rows > 0
        else None
    )

    completeness_score = (
        round(completeness_raw, 2)
        if completeness_raw is not None
        else None
    )

    uniqueness_score = (
        round(uniqueness_raw, 2)
        if uniqueness_raw is not None
        else None
    )

    validity_score = None
    consistency_score = None
    accuracy_score = None

    measurable_scores = [
        score
        for score in [completeness_raw, uniqueness_raw]
        if score is not None
    ]

    overall_score = (
        round(sum(measurable_scores) / len(measurable_scores), 2)
        if measurable_scores
        else None
    )

    return {
        "total_rows": int(total_rows),
        "total_columns": int(total_columns),
        "total_cells": int(total_cells),
        "missing_cells": missing_cells,
        "missing_percentage": round(missing_percentage, 2),
        "duplicate_rows": duplicate_rows,
        "duplicate_percentage": round(duplicate_percentage, 2),
        "constant_columns": constant_columns,
        "high_missing_columns": high_missing_columns,
        "dimensions": {
            "completeness": completeness_score,
            "uniqueness": uniqueness_score,
            "validity": validity_score,
            "consistency": consistency_score,
            "accuracy": accuracy_score,
        },
        "quality_score": overall_score,
    }