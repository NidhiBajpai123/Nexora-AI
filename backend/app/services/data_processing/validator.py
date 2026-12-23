
import re
from collections.abc import Callable
from typing import Any

import pandas as pd


def _validate_dataframe(dataframe: pd.DataFrame) -> None:
    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError("Input must be a Pandas DataFrame.")

    if dataframe.columns.has_duplicates:
        raise ValueError("Duplicate column names are not supported.")


def _validate_columns(
    dataframe: pd.DataFrame,
    columns: list[str],
) -> None:
    if not isinstance(columns, list) or not columns:
        raise ValueError("At least one column must be selected.")

    if len(columns) != len(set(columns)):
        raise ValueError("Duplicate column selections are not allowed.")

    unknown = set(columns) - set(dataframe.columns)

    if unknown:
        raise ValueError(f"Unknown columns: {sorted(unknown)}")


def _make_issue(
    rule: str,
    column: str,
    row_indices: list,
    message: str,
    severity: str = "error",
) -> dict:
    return {
        "rule": rule,
        "column": column,
        "severity": severity,
        "message": message,
        "affected_rows": len(row_indices),
        "row_indices": row_indices,
    }


def validate_required_values(
    dataframe: pd.DataFrame,
    columns: list[str],
) -> list[dict]:
    """Find missing values in required columns."""

    _validate_dataframe(dataframe)
    _validate_columns(dataframe, columns)

    issues = []

    for column in columns:
        missing_indices = dataframe.index[
            dataframe[column].isna()
        ].tolist()

        if missing_indices:
            issues.append(
                _make_issue(
                    "required",
                    column,
                    missing_indices,
                    "Required values are missing.",
                )
            )

    return issues


def validate_data_types(
    dataframe: pd.DataFrame,
    expected_types: dict[str, str],
) -> list[dict]:
    """Check whether columns match expected data types."""

    _validate_dataframe(dataframe)

    if not isinstance(expected_types, dict) or not expected_types:
        raise ValueError("Expected data types must be provided.")

    _validate_columns(dataframe, list(expected_types))

    type_checks = {
        "numeric": lambda s: (
            pd.api.types.is_numeric_dtype(s)
            and not pd.api.types.is_bool_dtype(s)
        ),
        "integer": lambda s: pd.api.types.is_integer_dtype(s),
        "float": lambda s: pd.api.types.is_float_dtype(s),
        "string": lambda s: (
            pd.api.types.is_string_dtype(s)
            or pd.api.types.is_object_dtype(s)
        ),
        "boolean": lambda s: pd.api.types.is_bool_dtype(s),
        "datetime": lambda s: pd.api.types.is_datetime64_any_dtype(s),
    }

    issues = []

    for column, expected in expected_types.items():
        if expected not in type_checks:
            raise ValueError(
                f"Unsupported expected data type: {expected}"
            )

        series = dataframe[column]
        valid = type_checks[expected](series)

        if not valid:
            issues.append(
                _make_issue(
                    "data_type",
                    column,
                    dataframe.index.tolist(),
                    f"Expected {expected}, found {series.dtype}.",
                )
            )

    return issues


def validate_numeric_range(
    dataframe: pd.DataFrame,
    rules: dict[str, dict[str, float | int | None]],
) -> list[dict]:
    """Validate numeric columns against minimum and maximum limits."""

    _validate_dataframe(dataframe)

    if not isinstance(rules, dict) or not rules:
        raise ValueError("At least one range rule must be provided.")

    _validate_columns(dataframe, list(rules))

    issues = []

    for column, limits in rules.items():
        if not isinstance(limits, dict):
            raise ValueError(
                f"Range limits for '{column}' must be a dictionary."
            )

        minimum = limits.get("min")
        maximum = limits.get("max")

        if minimum is None and maximum is None:
            raise ValueError(
                f"At least one range limit is required for '{column}'."
            )

        if (
            minimum is not None
            and maximum is not None
            and minimum > maximum
        ):
            raise ValueError(
                f"Minimum cannot exceed maximum for '{column}'."
            )

        series = dataframe[column]

        if (
            not pd.api.types.is_numeric_dtype(series)
            or pd.api.types.is_bool_dtype(series)
        ):
            raise ValueError(
                f"Column '{column}' must be numeric and non-Boolean."
            )

        invalid = pd.Series(False, index=series.index)

        if minimum is not None:
            invalid |= series.notna() & (series < minimum)

        if maximum is not None:
            invalid |= series.notna() & (series > maximum)

        invalid_indices = dataframe.index[invalid].tolist()

        if invalid_indices:
            issues.append(
                _make_issue(
                    "numeric_range",
                    column,
                    invalid_indices,
                    f"Values must be between {minimum} and {maximum}.",
                )
            )

    return issues


def validate_unique_values(
    dataframe: pd.DataFrame,
    columns: list[str],
) -> list[dict]:
    """Find duplicated values in selected columns."""

    _validate_dataframe(dataframe)
    _validate_columns(dataframe, columns)

    issues = []

    for column in columns:
        duplicated = dataframe[column].notna() & dataframe[
            column
        ].duplicated(keep=False)

        indices = dataframe.index[duplicated].tolist()

        if indices:
            issues.append(
                _make_issue(
                    "unique",
                    column,
                    indices,
                    "Duplicate values found.",
                )
            )

    return issues


def validate_allowed_values(
    dataframe: pd.DataFrame,
    allowed_values: dict[str, list[Any] | set[Any] | tuple],
) -> list[dict]:
    """Check values against an allowed set."""

    _validate_dataframe(dataframe)

    if not isinstance(allowed_values, dict) or not allowed_values:
        raise ValueError("Allowed values must be provided.")

    _validate_columns(dataframe, list(allowed_values))

    issues = []

    for column, allowed in allowed_values.items():
        if not isinstance(allowed, (list, set, tuple)) or not allowed:
            raise ValueError(
                f"Allowed values for '{column}' must be non-empty."
            )

        invalid = dataframe[column].notna() & ~dataframe[
            column
        ].isin(allowed)

        indices = dataframe.index[invalid].tolist()

        if indices:
            issues.append(
                _make_issue(
                    "allowed_values",
                    column,
                    indices,
                    "Values outside the allowed set were found.",
                )
            )

    return issues


def validate_email_format(
    dataframe: pd.DataFrame,
    columns: list[str],
) -> list[dict]:
    """Check email address formats in selected columns."""

    _validate_dataframe(dataframe)
    _validate_columns(dataframe, columns)

    email_pattern = re.compile(
        r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+"
        r"@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$"
    )

    issues = []

    for column in columns:
        invalid = dataframe[column].notna() & ~dataframe[
            column
        ].map(
            lambda value: (
                isinstance(value, str)
                and bool(email_pattern.fullmatch(value.strip()))
            )
        )

        indices = dataframe.index[invalid].tolist()

        if indices:
            issues.append(
                _make_issue(
                    "email_format",
                    column,
                    indices,
                    "Invalid email address format.",
                )
            )

    return issues


def validate_custom_rule(
    dataframe: pd.DataFrame,
    column: str,
    rule: Callable[[Any], bool],
    rule_name: str = "custom_rule",
    message: str = "Custom validation rule failed.",
) -> list[dict]:
    """Validate column values using a caller-provided rule."""

    _validate_dataframe(dataframe)
    _validate_columns(dataframe, [column])

    if not callable(rule):
        raise ValueError("Custom rule must be callable.")

    if not isinstance(rule_name, str) or not rule_name.strip():
        raise ValueError("Rule name must be a non-empty string.")

    if not isinstance(message, str) or not message.strip():
        raise ValueError("Validation message must be a non-empty string.")

    invalid_indices = []

    for index, value in dataframe[column].items():
        if pd.isna(value):
            continue

        try:
            result = rule(value)
        except Exception as exc:
            raise ValueError(
                f"Custom rule '{rule_name}' failed for row {index}."
            ) from exc

        if not isinstance(result, bool):
            raise ValueError(
                "Custom rule must return a Boolean value."
            )

        if not result:
            invalid_indices.append(index)

    if not invalid_indices:
        return []

    return [
        _make_issue(
            rule_name,
            column,
            invalid_indices,
            message,
        )
    ]


def validate_dataset(
    dataframe: pd.DataFrame,
    rules: dict,
) -> dict:
    """Run configured validation rules and generate a report."""

    _validate_dataframe(dataframe)

    if not isinstance(rules, dict):
        raise TypeError("Validation rules must be a dictionary.")

    supported_rules = {
        "required": validate_required_values,
        "data_types": validate_data_types,
        "numeric_range": validate_numeric_range,
        "unique": validate_unique_values,
        "allowed_values": validate_allowed_values,
        "email_format": validate_email_format,
    }

    column_rules = {"required", "unique", "email_format"}

    issues = []

    for rule_name, configuration in rules.items():
        if rule_name not in supported_rules:
            raise ValueError(
                f"Unsupported validation rule: {rule_name}"
            )

        if not isinstance(configuration, dict):
            raise ValueError(
                f"Configuration for '{rule_name}' must be a dictionary."
            )

        if rule_name in column_rules:
            if set(configuration) != {"columns"}:
                raise ValueError(
                    f"Configuration for '{rule_name}' "
                    "must contain only a 'columns' key."
                )

            rule_configuration = configuration["columns"]
        else:
            rule_configuration = configuration

        issues.extend(
            supported_rules[rule_name](
                dataframe,
                rule_configuration,
            )
        )

    error_count = sum(
        issue["severity"] == "error"
        for issue in issues
    )

    warning_count = sum(
        issue["severity"] == "warning"
        for issue in issues
    )

    affected_rows = set()

    for issue in issues:
        affected_rows.update(issue["row_indices"])

    return {
        "status": "passed" if not issues else "failed",
        "total_rows": len(dataframe),
        "total_columns": len(dataframe.columns),
        "total_rules": len(rules),
        "total_issues": len(issues),
        "error_count": error_count,
        "warning_count": warning_count,
        "affected_rows": len(affected_rows),
        "issues": issues,
    }