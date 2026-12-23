
from enum import Enum

import pandas as pd


class MissingValueStrategy(str, Enum):
    DROP = "drop"
    MEAN = "mean"
    MEDIAN = "median"
    MODE = "mode"
    CONSTANT = "constant"
    KEEP = "keep"


class DuplicateStrategy(str, Enum):
    DROP = "drop"
    KEEP = "keep"


class TextCleaningStrategy(str, Enum):
    TRIM = "trim"
    NORMALIZE_CASE = "normalize_case"
    STANDARDIZE = "standardize"
    KEEP = "keep"


class OutlierDetectionMethod(str, Enum):
    IQR = "iqr"
    Z_SCORE = "z_score"


class OutlierTreatmentStrategy(str, Enum):
    DROP = "drop"
    CAP = "cap"
    KEEP = "keep"


def clean_missing_values(
    dataframe: pd.DataFrame,
    strategies: dict[str, MissingValueStrategy],
    constant_values: dict[str, object] | None = None,
) -> tuple[pd.DataFrame, dict]:
    """Handle missing values using configurable column-level strategies."""

    if dataframe.columns.has_duplicates:
        raise ValueError(
            "Missing-value cleaning requires unique column names."
        )

    cleaned_dataframe = dataframe.copy(deep=True)
    constant_values = constant_values or {}

    unknown_columns = set(strategies) - set(dataframe.columns)

    if unknown_columns:
        raise ValueError(
            f"Unknown columns in cleaning strategies: {sorted(unknown_columns)}"
        )

    report = {
        "columns": {},
        "total_values_filled": 0,
        "total_rows_removed": 0,
    }

    original_rows = len(cleaned_dataframe)

    for column, strategy in strategies.items():

        if not isinstance(strategy, MissingValueStrategy):
            try:
                strategy = MissingValueStrategy(strategy)
            except (ValueError, TypeError) as exc:
                raise ValueError(
                    f"Unsupported missing-value strategy for '{column}'."
                ) from exc

        missing_before = int(cleaned_dataframe[column].isna().sum())

        if strategy == MissingValueStrategy.KEEP:
            pass

        elif strategy == MissingValueStrategy.DROP:
            cleaned_dataframe = cleaned_dataframe.dropna(
                subset=[column]
            )

        elif strategy in {
            MissingValueStrategy.MEAN,
            MissingValueStrategy.MEDIAN,
        }:
            column_data = cleaned_dataframe[column]

            if cleaned_dataframe.empty:
                pass

            elif column_data.dropna().empty:
                raise ValueError(
                    f"Cannot calculate an imputation value for "
                    f"all-missing column '{column}'."
                )

            elif (
                not pd.api.types.is_numeric_dtype(column_data)
                or pd.api.types.is_bool_dtype(column_data)
            ):
                raise ValueError(
                    f"Mean and median strategies require a numeric "
                    f"non-Boolean column: '{column}'."
                )

            else:
                fill_value = (
                    column_data.mean()
                    if strategy == MissingValueStrategy.MEAN
                    else column_data.median()
                )

                cleaned_dataframe[column] = column_data.fillna(
                    fill_value
                )

        elif strategy == MissingValueStrategy.MODE:
            if not cleaned_dataframe.empty:
                modes = cleaned_dataframe[column].mode(dropna=True)

                if modes.empty:
                    raise ValueError(
                        f"Cannot calculate a mode for all-missing "
                        f"column '{column}'."
                    )

                cleaned_dataframe[column] = cleaned_dataframe[
                    column
                ].fillna(modes.iloc[0])

        elif strategy == MissingValueStrategy.CONSTANT:
            if missing_before > 0 and column not in constant_values:
                raise ValueError(
                    f"A constant value must be provided for '{column}'."
                )

            if missing_before > 0:
                cleaned_dataframe[column] = cleaned_dataframe[
                    column
                ].fillna(constant_values[column])

        missing_after = int(cleaned_dataframe[column].isna().sum())

        values_filled = (
            max(0, missing_before - missing_after)
            if strategy not in {
                MissingValueStrategy.DROP,
                MissingValueStrategy.KEEP,
            }
            else 0
        )

        report["columns"][column] = {
            "strategy": strategy.value,
            "missing_before": missing_before,
            "missing_after": missing_after,
            "values_filled": values_filled,
        }

    report["total_values_filled"] = sum(
        item["values_filled"]
        for item in report["columns"].values()
    )

    report["total_rows_removed"] = (
        original_rows - len(cleaned_dataframe)
    )

    return cleaned_dataframe, report


def clean_duplicate_rows(
    dataframe: pd.DataFrame,
    strategy: DuplicateStrategy = DuplicateStrategy.DROP,
) -> tuple[pd.DataFrame, dict]:
    """Detect and optionally remove duplicate rows."""

    if not isinstance(strategy, DuplicateStrategy):
        try:
            strategy = DuplicateStrategy(strategy)
        except (ValueError, TypeError) as exc:
            raise ValueError(
                "Unsupported duplicate-row cleaning strategy."
            ) from exc

    cleaned_dataframe = dataframe.copy(deep=True)

    duplicate_count = int(cleaned_dataframe.duplicated().sum())

    if strategy == DuplicateStrategy.DROP:
        cleaned_dataframe = cleaned_dataframe.drop_duplicates()

    return cleaned_dataframe, {
        "strategy": strategy.value,
        "duplicate_rows_detected": duplicate_count,
        "duplicate_rows_removed": (
            duplicate_count
            if strategy == DuplicateStrategy.DROP
            else 0
        ),
        "total_rows_before": len(dataframe),
        "total_rows_after": len(cleaned_dataframe),
    }


def clean_text_values(
    dataframe: pd.DataFrame,
    strategies: dict[str, TextCleaningStrategy],
) -> tuple[pd.DataFrame, dict]:
    """Clean text columns using configurable column-level strategies."""

    if dataframe.columns.has_duplicates:
        raise ValueError(
            "Text cleaning requires unique column names."
        )

    unknown_columns = set(strategies) - set(dataframe.columns)

    if unknown_columns:
        raise ValueError(
            f"Unknown columns in cleaning strategies: "
            f"{sorted(unknown_columns)}"
        )

    cleaned_dataframe = dataframe.copy(deep=True)

    report = {
        "columns": {},
        "total_values_modified": 0,
    }

    for column, strategy in strategies.items():

        if not isinstance(strategy, TextCleaningStrategy):
            try:
                strategy = TextCleaningStrategy(strategy)
            except (ValueError, TypeError) as exc:
                raise ValueError(
                    f"Unsupported text cleaning strategy for '{column}'."
                ) from exc

        column_data = cleaned_dataframe[column]

        if not (
            pd.api.types.is_object_dtype(column_data)
            or pd.api.types.is_string_dtype(column_data)
        ):
            raise ValueError(
                f"Text cleaning requires a text column: '{column}'."
            )

        original_values = column_data.copy(deep=True)

        if strategy == TextCleaningStrategy.KEEP:
            cleaned_values = column_data.copy(deep=True)

        elif strategy == TextCleaningStrategy.TRIM:
            cleaned_values = column_data.str.strip()

        elif strategy == TextCleaningStrategy.NORMALIZE_CASE:
            cleaned_values = column_data.str.lower()

        elif strategy == TextCleaningStrategy.STANDARDIZE:
            cleaned_values = (
                column_data
                .str.strip()
                .str.lower()
                .str.replace(r"\s+", " ", regex=True)
            )

        cleaned_dataframe[column] = cleaned_values

        modified_count = int(
            (original_values != cleaned_values)
            .fillna(False)
            .sum()
        )

        report["columns"][column] = {
            "strategy": strategy.value,
            "values_modified": modified_count,
            "missing_values": int(cleaned_values.isna().sum()),
        }

    report["total_values_modified"] = sum(
        item["values_modified"]
        for item in report["columns"].values()
    )

    return cleaned_dataframe, report


def detect_outliers(
    dataframe: pd.DataFrame,
    columns: list[str],
    method: OutlierDetectionMethod = OutlierDetectionMethod.IQR,
    iqr_multiplier: float = 1.5,
    z_score_threshold: float = 3.0,
) -> tuple[pd.Series, dict]:
    """Detect statistical outliers in selected numeric columns."""

    if dataframe.columns.has_duplicates:
        raise ValueError(
            "Outlier detection requires unique column names."
        )

    if not isinstance(method, OutlierDetectionMethod):
        try:
            method = OutlierDetectionMethod(method)
        except (ValueError, TypeError) as exc:
            raise ValueError(
                "Unsupported outlier detection method."
            ) from exc

    if not columns:
        raise ValueError("At least one column must be selected.")

    unknown_columns = set(columns) - set(dataframe.columns)

    if unknown_columns:
        raise ValueError(
            f"Unknown columns: {sorted(unknown_columns)}"
        )

    if iqr_multiplier <= 0:
        raise ValueError("IQR multiplier must be greater than zero.")

    if z_score_threshold <= 0:
        raise ValueError("Z-score threshold must be greater than zero.")

    report = {
        "method": method.value,
        "columns": {},
        "total_outlier_cells": 0,
        "rows_with_outliers": 0,
    }

    outlier_masks = []

    for column in columns:
        column_data = dataframe[column]

        # An entirely missing column has no values to evaluate.
        if column_data.isna().all():
            outlier_mask = pd.Series(
                False,
                index=dataframe.index,
                dtype=bool,
            )

            report["columns"][column] = {
                "outlier_count": 0,
                "lower_bound": None,
                "upper_bound": None,
            }

            outlier_masks.append(outlier_mask)
            continue

        if (
            not pd.api.types.is_numeric_dtype(column_data)
            or pd.api.types.is_bool_dtype(column_data)
        ):
            raise ValueError(
                f"Outlier detection requires a numeric "
                f"non-Boolean column: '{column}'."
            )

        finite_data = column_data[
            column_data.notna()
            & column_data.isin(
                [float("inf"), float("-inf")]
            ).eq(False)
        ]

        if method == OutlierDetectionMethod.IQR:
            if finite_data.empty:
                lower_bound = None
                upper_bound = None

                outlier_mask = pd.Series(
                    False,
                    index=dataframe.index,
                    dtype=bool,
                )
            else:
                q1 = finite_data.quantile(0.25)
                q3 = finite_data.quantile(0.75)
                iqr = q3 - q1

                lower_bound = q1 - iqr_multiplier * iqr
                upper_bound = q3 + iqr_multiplier * iqr

                outlier_mask = (
                    (column_data < lower_bound)
                    | (column_data > upper_bound)
                ).fillna(False)

        else:
            if finite_data.empty:
                lower_bound = None
                upper_bound = None

                outlier_mask = pd.Series(
                    False,
                    index=dataframe.index,
                    dtype=bool,
                )

            else:
                mean = finite_data.mean()
                standard_deviation = finite_data.std(ddof=0)

                if standard_deviation == 0:
                    outlier_mask = pd.Series(
                        False,
                        index=dataframe.index,
                        dtype=bool,
                    )
                    lower_bound = None
                    upper_bound = None
                else:
                    lower_bound = mean - (
                        z_score_threshold * standard_deviation
                    )
                    upper_bound = mean + (
                        z_score_threshold * standard_deviation
                    )

                    outlier_mask = (
                        (column_data < lower_bound)
                        | (column_data > upper_bound)
                    ).fillna(False)

        outlier_count = int(outlier_mask.sum())

        report["columns"][column] = {
            "outlier_count": outlier_count,
            "lower_bound": (
                None if lower_bound is None or pd.isna(lower_bound)
                else float(lower_bound)
            ),
            "upper_bound": (
                None if upper_bound is None or pd.isna(upper_bound)
                else float(upper_bound)
            ),
        }

        report["total_outlier_cells"] += outlier_count
        outlier_masks.append(outlier_mask)

    combined_mask = pd.concat(
        outlier_masks,
        axis=1,
    ).any(axis=1)

    report["rows_with_outliers"] = int(combined_mask.sum())

    return combined_mask, report


def treat_outliers(
    dataframe: pd.DataFrame,
    columns: list[str],
    method: OutlierDetectionMethod = OutlierDetectionMethod.IQR,
    strategy: OutlierTreatmentStrategy = OutlierTreatmentStrategy.KEEP,
    iqr_multiplier: float = 1.5,
    z_score_threshold: float = 3.0,
) -> tuple[pd.DataFrame, dict]:
    """Detect and treat outliers in selected numeric columns."""

    if not isinstance(strategy, OutlierTreatmentStrategy):
        try:
            strategy = OutlierTreatmentStrategy(strategy)
        except (ValueError, TypeError) as exc:
            raise ValueError(
                "Unsupported outlier treatment strategy."
            ) from exc

    outlier_mask, detection_report = detect_outliers(
        dataframe=dataframe,
        columns=columns,
        method=method,
        iqr_multiplier=iqr_multiplier,
        z_score_threshold=z_score_threshold,
    )

    cleaned_dataframe = dataframe.copy(deep=True)

    report = {
        "strategy": strategy.value,
        "method": detection_report["method"],
        "columns": {},
        "total_outlier_cells_detected": (
            detection_report["total_outlier_cells"]
        ),
        "total_outlier_cells_treated": 0,
        "rows_removed": 0,
        "total_rows_before": len(dataframe),
        "total_rows_after": len(dataframe),
    }

    if strategy == OutlierTreatmentStrategy.DROP:
        cleaned_dataframe = cleaned_dataframe.loc[
            ~outlier_mask
        ].copy()

        report["rows_removed"] = (
            len(dataframe) - len(cleaned_dataframe)
        )

    elif strategy == OutlierTreatmentStrategy.CAP:
        for column in columns:
            column_report = detection_report["columns"][column]

            lower_bound = column_report["lower_bound"]
            upper_bound = column_report["upper_bound"]

            if lower_bound is None or upper_bound is None:
                treated_count = 0
            else:
                column_mask = (
                    (cleaned_dataframe[column] < lower_bound)
                    | (cleaned_dataframe[column] > upper_bound)
                ).fillna(False)

                treated_count = int(column_mask.sum())

                cleaned_dataframe[column] = (
                    cleaned_dataframe[column]
                    .clip(lower=lower_bound, upper=upper_bound)
                )

            report["columns"][column] = {
                "outliers_detected": (
                    column_report["outlier_count"]
                ),
                "outliers_treated": treated_count,
                "lower_bound": lower_bound,
                "upper_bound": upper_bound,
            }

            report["total_outlier_cells_treated"] += treated_count

    if strategy != OutlierTreatmentStrategy.CAP:
        for column in columns:
            report["columns"][column] = {
                "outliers_detected": (
                    detection_report["columns"][column]["outlier_count"]
                ),
                "outliers_treated": (
                    detection_report["columns"][column]["outlier_count"]
                    if strategy == OutlierTreatmentStrategy.DROP
                    else 0
                ),
            }

    report["total_rows_after"] = len(cleaned_dataframe)

    return cleaned_dataframe, report