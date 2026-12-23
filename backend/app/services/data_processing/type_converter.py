
from enum import Enum

import numpy as np
import pandas as pd


class DataTypeTarget(str, Enum):
    NUMERIC = "numeric"
    INTEGER = "integer"
    STRING = "string"
    DATETIME = "datetime"


def convert_data_types(
    dataframe: pd.DataFrame,
    conversions: dict,
) -> tuple[pd.DataFrame, dict]:
    """Convert selected columns to explicitly requested data types.

    Invalid non-missing values raise ValueError. The original DataFrame
    is never modified.
    """

    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError("Input must be a Pandas DataFrame.")

    if not isinstance(conversions, dict):
        raise TypeError("Conversions must be provided as a dictionary.")

    if dataframe.columns.has_duplicates:
        raise ValueError("Duplicate column names are not supported.")

    unknown_columns = set(conversions) - set(dataframe.columns)

    if unknown_columns:
        raise ValueError(
            f"Unknown columns: {sorted(map(str, unknown_columns))}"
        )

    cleaned_dataframe = dataframe.copy(deep=True)
    column_reports = {}

    for column, requested_target in conversions.items():
        try:
            target = DataTypeTarget(requested_target)
        except (ValueError, TypeError):
            raise ValueError(
                f"Unsupported conversion target for column '{column}'."
            ) from None

        original = dataframe[column]
        missing_mask = original.isna()
        missing_count = int(missing_mask.sum())

        try:
            if target == DataTypeTarget.NUMERIC:
                converted = pd.to_numeric(original, errors="coerce")

            elif target == DataTypeTarget.INTEGER:
                numeric = pd.to_numeric(original, errors="coerce")

                invalid_numeric = (
                    numeric.isna() & ~missing_mask
                )

                finite_mask = pd.Series(
                    np.isfinite(
                        numeric.to_numpy(
                            dtype="float64",
                            na_value=np.nan,
                        )
                    ),
                    index=numeric.index,
                )

                fractional_mask = (
                    numeric.notna()
                    & finite_mask
                    & numeric.mod(1).ne(0)
                )

                invalid_mask = (
                    invalid_numeric
                    | (numeric.notna() & ~finite_mask)
                    | fractional_mask
                )

                if invalid_mask.any():
                    raise ValueError(
                        f"Column '{column}' contains "
                        f"{int(invalid_mask.sum())} invalid integer value(s)."
                    )

                converted = numeric.astype("Int64")

            elif target == DataTypeTarget.STRING:
                converted = original.astype("string")

            elif target == DataTypeTarget.DATETIME:
                converted = pd.to_datetime(
                    original,
                    errors="coerce",
                    format="mixed",
                )

            else:
                raise ValueError(
                    f"Unsupported conversion target for column '{column}'."
                )

        except (ValueError, TypeError, OverflowError) as exc:
            if str(exc).startswith("Column '"):
                raise

            raise ValueError(
                f"Unable to convert column '{column}' "
                f"to {target.value}."
            ) from exc

        invalid_mask = converted.isna() & ~missing_mask
        invalid_count = int(invalid_mask.sum())

        if invalid_count:
            raise ValueError(
                f"Column '{column}' contains {invalid_count} "
                f"value(s) that cannot be converted to {target.value}."
            )

        # Assign by column position to avoid index-alignment surprises.
        position = dataframe.columns.get_loc(column)
        cleaned_dataframe.isetitem(position, converted)

        column_reports[str(column)] = {
            "source_dtype": str(original.dtype),
            "target_dtype": str(converted.dtype),
            "converted_values": int(len(original) - missing_count),
            "missing_values": missing_count,
            "invalid_values": 0,
        }

    return cleaned_dataframe, {
        "columns_converted": len(column_reports),
        "total_values_converted": sum(
            report["converted_values"]
            for report in column_reports.values()
        ),
        "total_missing_values": sum(
            report["missing_values"]
            for report in column_reports.values()
        ),
        "columns": column_reports,
    }
