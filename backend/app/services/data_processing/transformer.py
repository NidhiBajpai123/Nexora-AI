
from enum import Enum

import pandas as pd
from sklearn.preprocessing import LabelEncoder, MinMaxScaler, StandardScaler


class EncodingStrategy(str, Enum):
    ONE_HOT = "one_hot"
    LABEL = "label"


class ScalingStrategy(str, Enum):
    MIN_MAX = "min_max"
    STANDARD = "standard"


class DateTimeFeature(str, Enum):
    YEAR = "year"
    MONTH = "month"
    DAY = "day"
    QUARTER = "quarter"
    DAY_OF_WEEK = "day_of_week"
    IS_WEEKEND = "is_weekend"
    HOUR = "hour"
    MINUTE = "minute"
    SECOND = "second"


class DateDifferenceUnit(str, Enum):
    DAYS = "days"
    HOURS = "hours"
    MINUTES = "minutes"
    SECONDS = "seconds"


def encode_categorical_values(
    dataframe: pd.DataFrame,
    columns: list[str],
    strategy: EncodingStrategy = EncodingStrategy.ONE_HOT,
) -> tuple[pd.DataFrame, dict]:
    """Encode selected categorical columns while preserving missing values."""

    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError("Input must be a Pandas DataFrame.")

    if dataframe.columns.has_duplicates:
        raise ValueError("Duplicate column names are not supported.")

    if not columns:
        raise ValueError("At least one column must be selected.")

    if len(columns) != len(set(columns)):
        raise ValueError("Duplicate column selections are not allowed.")

    if not isinstance(strategy, EncodingStrategy):
        try:
            strategy = EncodingStrategy(strategy)
        except (TypeError, ValueError) as exc:
            raise ValueError("Unsupported encoding strategy.") from exc

    unknown_columns = set(columns) - set(dataframe.columns)

    if unknown_columns:
        raise ValueError(f"Unknown columns: {sorted(unknown_columns)}")

    transformed = dataframe.copy(deep=True)
    column_reports = {}

    for column in columns:
        series = transformed[column]

        if not (
            pd.api.types.is_object_dtype(series)
            or isinstance(series.dtype, pd.CategoricalDtype)
            or pd.api.types.is_string_dtype(series)
        ):
            raise ValueError(
                f"Column '{column}' must contain categorical text values."
            )

        missing_mask = series.isna()
        non_missing = series.dropna()

        if strategy == EncodingStrategy.ONE_HOT:
            if non_missing.empty:
                encoded = pd.DataFrame(index=series.index)
                categories = []
            else:
                encoded = pd.get_dummies(
                    series,
                    prefix=column,
                    dummy_na=False,
                    dtype=int,
                )

                categories = [
                    str(value) for value in non_missing.unique()
                ]

                if missing_mask.any():
                    encoded = encoded.astype("float64")
                    encoded.loc[
                        missing_mask, encoded.columns[0]
                    ] = float("nan")

            transformed = transformed.drop(columns=[column])
            transformed = pd.concat(
                [transformed, encoded],
                axis=1,
            )

            column_reports[column] = {
                "strategy": strategy.value,
                "categories": categories,
                "created_columns": list(encoded.columns),
                "missing_values": int(missing_mask.sum()),
            }

        else:
            encoder = LabelEncoder()

            if not non_missing.empty:
                encoded_values = encoder.fit_transform(
                    non_missing.astype(str)
                )

                encoded_series = pd.Series(
                    float("nan"),
                    index=series.index,
                    dtype="float64",
                )

                encoded_series.loc[non_missing.index] = encoded_values
                transformed[column] = encoded_series

                categories = encoder.classes_.tolist()
            else:
                categories = []

                transformed[column] = pd.Series(
                    float("nan"),
                    index=series.index,
                    dtype="float64",
                )

            column_reports[column] = {
                "strategy": strategy.value,
                "categories": categories,
                "category_count": len(categories),
                "missing_values": int(missing_mask.sum()),
            }

    return transformed, {
        "operation": "categorical_encoding",
        "strategy": strategy.value,
        "columns": column_reports,
        "original_shape": list(dataframe.shape),
        "transformed_shape": list(transformed.shape),
    }


def scale_numeric_values(
    dataframe: pd.DataFrame,
    columns: list[str],
    strategy: ScalingStrategy = ScalingStrategy.MIN_MAX,
) -> tuple[pd.DataFrame, dict]:
    """Scale selected numeric columns while preserving missing values."""

    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError("Input must be a Pandas DataFrame.")

    if dataframe.columns.has_duplicates:
        raise ValueError("Duplicate column names are not supported.")

    if not columns:
        raise ValueError("At least one column must be selected.")

    if len(columns) != len(set(columns)):
        raise ValueError("Duplicate column selections are not allowed.")

    if not isinstance(strategy, ScalingStrategy):
        try:
            strategy = ScalingStrategy(strategy)
        except (TypeError, ValueError) as exc:
            raise ValueError("Unsupported scaling strategy.") from exc

    unknown_columns = set(columns) - set(dataframe.columns)

    if unknown_columns:
        raise ValueError(f"Unknown columns: {sorted(unknown_columns)}")

    transformed = dataframe.copy(deep=True)
    column_reports = {}

    for column in columns:
        series = transformed[column]

        if series.isna().all():
            raise ValueError(
                f"Column '{column}' has no values to scale."
            )

        if (
            not pd.api.types.is_numeric_dtype(series)
            or pd.api.types.is_bool_dtype(series)
        ):
            raise ValueError(
                f"Column '{column}' must be numeric and non-Boolean."
            )

        if series.isin([float("inf"), float("-inf")]).any():
            raise ValueError(
                f"Column '{column}' contains infinite values."
            )

        non_missing = series.dropna()

        scaler = (
            MinMaxScaler()
            if strategy == ScalingStrategy.MIN_MAX
            else StandardScaler()
        )

        scaled_values = scaler.fit_transform(
            non_missing.to_numpy(dtype=float).reshape(-1, 1)
        ).flatten()

        scaled_series = pd.Series(
            pd.NA,
            index=series.index,
            dtype="Float64",
        )

        scaled_series.loc[non_missing.index] = scaled_values
        transformed[column] = scaled_series

        column_reports[column] = {
            "strategy": strategy.value,
            "values_scaled": int(len(non_missing)),
            "missing_values": int(series.isna().sum()),
            "original_minimum": float(non_missing.min()),
            "original_maximum": float(non_missing.max()),
            "constant_column": bool(non_missing.nunique() == 1),
        }

    return transformed, {
        "operation": "numeric_scaling",
        "strategy": strategy.value,
        "columns": column_reports,
        "original_shape": list(dataframe.shape),
        "transformed_shape": list(transformed.shape),
    }


def _parse_datetime_column(
    series: pd.Series,
    column: str,
) -> tuple[pd.Series, int, int]:
    """Parse date/time values and report invalid entries."""

    if (
        pd.api.types.is_numeric_dtype(series)
        or pd.api.types.is_bool_dtype(series)
    ):
        raise ValueError(
            f"Column '{column}' must contain date/time values, "
            "not numeric or Boolean values."
        )

    original_missing = int(series.isna().sum())

    try:
        parsed = pd.to_datetime(
            series,
            errors="coerce",
            format="mixed",
        )
    except (ValueError, TypeError, OverflowError) as exc:
        raise ValueError(
            f"Unable to parse date/time column '{column}'."
        ) from exc

    invalid_values = int(
        (series.notna() & parsed.isna()).sum()
    )

    return parsed, original_missing, invalid_values


def extract_datetime_features(
    dataframe: pd.DataFrame,
    columns: list[str],
    features: list[DateTimeFeature] | None = None,
) -> tuple[pd.DataFrame, dict]:
    """Extract configurable date/time features."""

    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError("Input must be a Pandas DataFrame.")

    if dataframe.columns.has_duplicates:
        raise ValueError("Duplicate column names are not supported.")

    if not columns:
        raise ValueError("At least one column must be selected.")

    if len(columns) != len(set(columns)):
        raise ValueError("Duplicate column selections are not allowed.")

    unknown_columns = set(columns) - set(dataframe.columns)

    if unknown_columns:
        raise ValueError(f"Unknown columns: {sorted(unknown_columns)}")

    if features is None:
        features = list(DateTimeFeature)

    if not features:
        raise ValueError("At least one date/time feature must be selected.")

    normalized_features = []

    for feature in features:
        if not isinstance(feature, DateTimeFeature):
            try:
                feature = DateTimeFeature(feature)
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    "Unsupported date/time feature."
                ) from exc

        if feature in normalized_features:
            raise ValueError(
                "Duplicate date/time features are not allowed."
            )

        normalized_features.append(feature)

    generated_columns = [
        f"{column}_{feature.value}"
        for column in columns
        for feature in normalized_features
    ]

    if len(generated_columns) != len(set(generated_columns)):
        raise ValueError("Generated feature names are not unique.")

    collisions = set(generated_columns) & set(dataframe.columns)

    if collisions:
        raise ValueError(
            f"Generated columns already exist: {sorted(collisions)}"
        )

    transformed = dataframe.copy(deep=True)
    column_reports = {}

    for column in columns:
        parsed, missing_count, invalid_count = (
            _parse_datetime_column(dataframe[column], column)
        )

        created_columns = []

        for feature in normalized_features:
            new_column = f"{column}_{feature.value}"

            if feature == DateTimeFeature.YEAR:
                values = parsed.dt.year.astype("Int64")

            elif feature == DateTimeFeature.MONTH:
                values = parsed.dt.month.astype("Int64")

            elif feature == DateTimeFeature.DAY:
                values = parsed.dt.day.astype("Int64")

            elif feature == DateTimeFeature.QUARTER:
                values = parsed.dt.quarter.astype("Int64")

            elif feature == DateTimeFeature.DAY_OF_WEEK:
                values = parsed.dt.day_of_week.astype("Int64")

            elif feature == DateTimeFeature.IS_WEEKEND:
                values = (
                    parsed.dt.day_of_week
                    .isin([5, 6])
                    .astype("boolean")
                )
                values = values.mask(parsed.isna(), pd.NA)

            elif feature == DateTimeFeature.HOUR:
                values = parsed.dt.hour.astype("Int64")

            elif feature == DateTimeFeature.MINUTE:
                values = parsed.dt.minute.astype("Int64")

            else:
                values = parsed.dt.second.astype("Int64")

            transformed[new_column] = values
            created_columns.append(new_column)

        column_reports[column] = {
            "created_columns": created_columns,
            "features_extracted": [
                feature.value for feature in normalized_features
            ],
            "missing_values": missing_count,
            "invalid_values": invalid_count,
            "valid_values": int(parsed.notna().sum()),
        }

    return transformed, {
        "operation": "datetime_feature_extraction",
        "columns": column_reports,
        "original_shape": list(dataframe.shape),
        "transformed_shape": list(transformed.shape),
    }


def calculate_date_difference(
    dataframe: pd.DataFrame,
    start_column: str,
    end_column: str,
    unit: DateDifferenceUnit = DateDifferenceUnit.DAYS,
    output_column: str = "date_difference",
) -> tuple[pd.DataFrame, dict]:
    """Calculate end date minus start date in the requested unit."""

    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError("Input must be a Pandas DataFrame.")

    if dataframe.columns.has_duplicates:
        raise ValueError("Duplicate column names are not supported.")

    if not isinstance(start_column, str) or not isinstance(end_column, str):
        raise ValueError("Date column names must be strings.")

    if not start_column or not end_column:
        raise ValueError("Both date columns must be specified.")

    if start_column == end_column:
        raise ValueError("Start and end columns must be different.")

    if start_column not in dataframe.columns:
        raise ValueError(f"Unknown column: {start_column}")

    if end_column not in dataframe.columns:
        raise ValueError(f"Unknown column: {end_column}")

    if not isinstance(output_column, str) or not output_column.strip():
        raise ValueError("Output column name must be a non-empty string.")

    if output_column in dataframe.columns:
        raise ValueError(
            f"Output column '{output_column}' already exists."
        )

    if not isinstance(unit, DateDifferenceUnit):
        try:
            unit = DateDifferenceUnit(unit)
        except (TypeError, ValueError) as exc:
            raise ValueError(
                "Unsupported date difference unit."
            ) from exc

    start_dates, start_missing, start_invalid = (
        _parse_datetime_column(dataframe[start_column], start_column)
    )

    end_dates, end_missing, end_invalid = (
        _parse_datetime_column(dataframe[end_column], end_column)
    )

    try:
        difference = end_dates - start_dates
    except (TypeError, ValueError) as exc:
        raise ValueError(
            "Date columns must have compatible time zones."
        ) from exc

    unit_seconds = {
        DateDifferenceUnit.DAYS: 86400,
        DateDifferenceUnit.HOURS: 3600,
        DateDifferenceUnit.MINUTES: 60,
        DateDifferenceUnit.SECONDS: 1,
    }

    result = (
        difference.dt.total_seconds()
        / unit_seconds[unit]
    ).astype("Float64")

    transformed = dataframe.copy(deep=True)
    transformed[output_column] = result

    return transformed, {
        "operation": "date_difference",
        "start_column": start_column,
        "end_column": end_column,
        "output_column": output_column,
        "unit": unit.value,
        "valid_values": int(result.notna().sum()),
        "missing_values": int(result.isna().sum()),
        "invalid_start_values": start_invalid,
        "invalid_end_values": end_invalid,
        "missing_start_values": start_missing,
        "missing_end_values": end_missing,
        "original_shape": list(dataframe.shape),
        "transformed_shape": list(transformed.shape),
    }