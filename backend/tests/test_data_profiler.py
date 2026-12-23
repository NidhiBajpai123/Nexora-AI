
import pandas as pd
import pytest

from backend.app.services.data_processing.profiler import profile_dataset


def test_profile_basic_dataset():
    dataframe = pd.DataFrame({
        "name": ["Alice", "Bob", "Charlie"],
        "age": [25, 30, 35],
    })

    result = profile_dataset(dataframe)

    assert result["total_rows"] == 3
    assert result["total_columns"] == 2
    assert result["duplicate_rows"] == 0
    assert len(result["columns"]) == 2


def test_profile_missing_values():
    dataframe = pd.DataFrame({
        "name": ["Alice", None, "Charlie"],
        "age": [25, 30, None],
    })

    result = profile_dataset(dataframe)

    assert result["columns"][0]["missing_values"] == 1
    assert result["columns"][1]["missing_values"] == 1


def test_profile_duplicate_rows():
    dataframe = pd.DataFrame({
        "name": ["Alice", "Bob", "Alice"],
        "age": [25, 30, 25],
    })

    result = profile_dataset(dataframe)

    assert result["duplicate_rows"] == 1


def test_profile_unique_values():
    dataframe = pd.DataFrame({
        "city": ["Pune", "Mumbai", "Pune"],
    })

    result = profile_dataset(dataframe)

    assert result["columns"][0]["unique_values"] == 2


def test_profile_empty_dataset():
    dataframe = pd.DataFrame()

    with pytest.raises(ValueError):
        profile_dataset(dataframe)


def test_profile_numeric_statistics():
    dataframe = pd.DataFrame({
        "sales": [10, 20, 30, 40, 50],
    })

    result = profile_dataset(dataframe)
    statistics = result["columns"][0]["statistics"]

    assert statistics["mean"] == 30.0
    assert statistics["median"] == 30.0
    assert statistics["minimum"] == 10.0
    assert statistics["maximum"] == 50.0
    assert statistics["standard_deviation"] == pytest.approx(15.8114, rel=1e-4)
    assert statistics["25th_percentile"] == 20.0
    assert statistics["50th_percentile"] == 30.0
    assert statistics["75th_percentile"] == 40.0


def test_profile_numeric_column_with_missing_values():
    dataframe = pd.DataFrame({
        "sales": [10, 20, None, 40],
    })

    result = profile_dataset(dataframe)

    statistics = result["columns"][0]["statistics"]

    assert result["columns"][0]["missing_values"] == 1
    assert statistics["mean"] == pytest.approx(23.3333, rel=1e-4)
    assert statistics["median"] == 20.0
    assert statistics["minimum"] == 10.0
    assert statistics["maximum"] == 40.0

def test_profile_categorical_statistics():
    dataframe = pd.DataFrame({
        "city": ["Pune", "Mumbai", "Pune", "Delhi", "Pune"],
    })

    result = profile_dataset(dataframe)
    statistics = result["columns"][0]["statistics"]

    assert statistics["mode"] == "Pune"
    assert statistics["distinct_categories"] == 3
    assert statistics["category_frequencies"] == {
        "Pune": 3,
        "Mumbai": 1,
        "Delhi": 1,
    }


def test_profile_categorical_column_with_missing_values():
    dataframe = pd.DataFrame({
        "department": ["HR", "IT", None, "IT"],
    })

    result = profile_dataset(dataframe)
    column = result["columns"][0]

    assert column["missing_values"] == 1
    assert column["statistics"]["mode"] == "IT"
    assert column["statistics"]["category_frequencies"] == {
        "IT": 2,
        "HR": 1,
    }


def test_profile_dataset_with_duplicate_column_names():
    dataframe = pd.DataFrame(
        [
            [25, 50000],
            [30, 60000],
            [35, 70000],
        ],
        columns=["value", "value"],
    )

    result = profile_dataset(dataframe)

    assert result["total_columns"] == 2
    assert len(result["columns"]) == 2
    assert result["columns"][0]["column_name"] == "value"
    assert result["columns"][1]["column_name"] == "value"


def test_profile_dataset_with_all_null_column():
    dataframe = pd.DataFrame({
        "name": ["Alice", "Bob", "Charlie"],
        "salary": [None, None, None],
    })

    result = profile_dataset(dataframe)

    salary_profile = result["columns"][1]

    assert salary_profile["column_name"] == "salary"
    assert salary_profile["missing_values"] == 3
    assert salary_profile["missing_percentage"] == 100.0
    assert salary_profile["unique_values"] == 0


def test_profile_dataset_with_zero_rows():
    dataframe = pd.DataFrame(columns=["name", "age", "salary"])

    result = profile_dataset(dataframe)

    assert result["total_rows"] == 0
    assert result["total_columns"] == 3
    assert result["duplicate_rows"] == 0
    assert len(result["columns"]) == 3

    for column in result["columns"]:
        assert column["missing_values"] == 0
        assert column["missing_percentage"] == 0.0


def test_profile_dataset_with_infinite_values():
    dataframe = pd.DataFrame({
        "amount": [100.0, float("inf"), float("-inf"), 200.0],
    })

    result = profile_dataset(dataframe)

    amount_profile = result["columns"][0]

    assert amount_profile["column_name"] == "amount"
    assert amount_profile["unique_values"] == 4
    assert amount_profile["statistics"]["mean"] == 150.0


def test_profile_dataset_with_extreme_values():
    dataframe = pd.DataFrame({
        "amount": [1e100, 2e100, 3e100],
    })

    result = profile_dataset(dataframe)

    amount_profile = result["columns"][0]

    assert amount_profile["statistics"]["mean"] == 2e100
    assert amount_profile["statistics"]["minimum"] == 1e100
    assert amount_profile["statistics"]["maximum"] == 3e100


def test_profile_dataset_with_mixed_data_types():
    dataframe = pd.DataFrame({
        "value": [100, "unknown", 200, None, "300"],
    })

    result = profile_dataset(dataframe)

    value_profile = result["columns"][0]

    assert value_profile["column_name"] == "value"
    assert value_profile["missing_values"] == 1
    assert value_profile["unique_values"] == 4
    assert value_profile["statistics"]["distinct_categories"] == 4


def test_profile_dataset_with_boolean_column():
    dataframe = pd.DataFrame({
        "is_active": [True, False, True, True, False],
    })

    result = profile_dataset(dataframe)

    column_profile = result["columns"][0]

    assert column_profile["column_name"] == "is_active"
    assert column_profile["unique_values"] == 2
    assert column_profile["statistics"]["mode"] == "True"
    assert column_profile["statistics"]["distinct_categories"] == 2
    assert column_profile["statistics"]["category_frequencies"] == {
        "True": 3,
        "False": 2,
    }