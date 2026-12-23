
import pandas as pd
import pytest

from backend.app.services.data_processing.validator import (
    validate_required_values,
    validate_data_types,
    validate_numeric_range,
    validate_unique_values,
    validate_allowed_values,
    validate_email_format,
    validate_custom_rule,
    validate_dataset,
)


def test_validate_required_values_detects_missing_values():
    dataframe = pd.DataFrame({"name": ["Alice", None, "Charlie"]})

    result = validate_required_values(dataframe, ["name"])

    assert result
    assert result[0]["affected_rows"] == 1


def test_validate_required_values_passes_complete_column():
    dataframe = pd.DataFrame({"name": ["Alice", "Bob"]})

    assert validate_required_values(dataframe, ["name"]) == []


def test_validate_data_types_detects_incorrect_type():
    dataframe = pd.DataFrame({"age": ["25", "30", "35"]})

    result = validate_data_types(dataframe, {"age": "numeric"})

    assert result


def test_validate_data_types_accepts_numeric_column():
    dataframe = pd.DataFrame({"age": [25, 30, 35]})

    assert validate_data_types(dataframe, {"age": "numeric"}) == []


def test_validate_numeric_range_detects_out_of_range_values():
    dataframe = pd.DataFrame({"salary": [20000, 50000, 150000]})

    result = validate_numeric_range(
        dataframe,
        {"salary": {"min": 25000, "max": 100000}},
    )

    assert result
    assert result[0]["affected_rows"] == 2


def test_validate_numeric_range_accepts_valid_values():
    dataframe = pd.DataFrame({"salary": [30000, 50000, 80000]})

    assert validate_numeric_range(
        dataframe,
        {"salary": {"min": 25000, "max": 100000}},
    ) == []


def test_validate_unique_values_detects_duplicates():
    dataframe = pd.DataFrame({"employee_id": [101, 102, 101, 103]})

    result = validate_unique_values(dataframe, ["employee_id"])

    assert result
    assert result[0]["affected_rows"] == 2


def test_validate_unique_values_accepts_unique_values():
    dataframe = pd.DataFrame({"employee_id": [101, 102, 103]})

    assert validate_unique_values(dataframe, ["employee_id"]) == []


def test_validate_allowed_values_detects_invalid_values():
    dataframe = pd.DataFrame({
        "department": ["HR", "IT", "Unknown"],
    })

    result = validate_allowed_values(
        dataframe,
        {"department": ["HR", "IT", "Finance"]},
    )

    assert result
    assert result[0]["affected_rows"] == 1


def test_validate_allowed_values_accepts_valid_values():
    dataframe = pd.DataFrame({
        "department": ["HR", "IT", "Finance"],
    })

    assert validate_allowed_values(
        dataframe,
        {"department": ["HR", "IT", "Finance"]},
    ) == []


def test_validate_email_format_detects_invalid_emails():
    dataframe = pd.DataFrame({
        "email": [
            "alice@example.com",
            "invalid-email",
            "bob@example.com",
        ],
    })

    result = validate_email_format(dataframe, ["email"])

    assert result
    assert result[0]["affected_rows"] == 1


def test_validate_email_format_accepts_valid_emails():
    dataframe = pd.DataFrame({
        "email": ["alice@example.com", "bob@example.org"],
    })

    assert validate_email_format(dataframe, ["email"]) == []


def test_validate_custom_rule_detects_failed_condition():
    dataframe = pd.DataFrame({"age": [20, 15, 30]})

    result = validate_custom_rule(
        dataframe,
        "age",
        lambda value: value >= 18,
        rule_name="minimum_age",
        message="Age must be at least 18.",
    )

    assert result
    assert result[0]["affected_rows"] == 1


def test_validate_custom_rule_accepts_valid_values():
    dataframe = pd.DataFrame({"age": [20, 25, 30]})

    assert validate_custom_rule(
        dataframe,
        "age",
        lambda value: value >= 18,
    ) == []


def test_validate_dataset_combines_validation_rules():
    dataframe = pd.DataFrame({
        "name": ["Alice", None, "Charlie"],
        "age": [25, 17, 150],
        "department": ["HR", "IT", "Unknown"],
    })

    rules = {
        "required": {"columns": ["name"]},
        "numeric_range": {
            "age": {"min": 18, "max": 100},
        },
        "allowed_values": {
            "department": ["HR", "IT", "Finance"],
        },
    }

    result = validate_dataset(dataframe, rules)

    assert result["status"] == "failed"
    assert result["error_count"] == 3
    assert result["total_rules"] == 3
    assert len(result["issues"]) == 3


def test_validate_dataset_passes_valid_dataset():
    dataframe = pd.DataFrame({
        "name": ["Alice", "Bob"],
        "age": [25, 30],
        "department": ["HR", "IT"],
    })

    rules = {
        "required": {"columns": ["name"]},
        "data_types": {"age": "integer"},
        "numeric_range": {
            "age": {"min": 18, "max": 100},
        },
        "unique": {"columns": ["name"]},
        "allowed_values": {
            "department": ["HR", "IT", "Finance"],
        },
    }

    result = validate_dataset(dataframe, rules)

    assert result["status"] == "passed"
    assert result["error_count"] == 0
    assert result["issues"] == []


def test_validation_does_not_modify_original_dataframe():
    dataframe = pd.DataFrame({
        "name": ["Alice", None],
        "age": [25, 17],
    })

    original = dataframe.copy(deep=True)

    validate_dataset(
        dataframe,
        {
            "required": {"columns": ["name"]},
            "numeric_range": {
                "age": {"min": 18},
            },
        },
    )

    pd.testing.assert_frame_equal(dataframe, original)


def test_validate_required_values_rejects_unknown_column():
    dataframe = pd.DataFrame({"name": ["Alice", "Bob"]})

    with pytest.raises(ValueError):
        validate_required_values(dataframe, ["unknown"])


def test_validate_numeric_range_rejects_unknown_column():
    dataframe = pd.DataFrame({"salary": [30000, 50000]})

    with pytest.raises(ValueError):
        validate_numeric_range(
            dataframe,
            {"unknown": {"min": 100}},
        )


def test_validate_dataset_rejects_unsupported_rule():
    dataframe = pd.DataFrame({"age": [20]})

    with pytest.raises(ValueError, match="Unsupported validation rule"):
        validate_dataset(dataframe, {"unknown_rule": {}})


def test_validate_dataset_rejects_invalid_column_configuration():
    dataframe = pd.DataFrame({"name": ["Alice"]})

    with pytest.raises(ValueError):
        validate_dataset(
            dataframe,
            {"required": {"invalid_key": ["name"]}},
        )