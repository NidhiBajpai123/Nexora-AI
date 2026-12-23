
import pandas as pd
import pytest

from backend.app.services.data_processing.transformer import (
    EncodingStrategy,
    ScalingStrategy,
    encode_categorical_values,
    scale_numeric_values,
)

from backend.app.services.data_processing.transformer import (
    DateTimeFeature,
    DateDifferenceUnit,
    extract_datetime_features,
    calculate_date_difference,
)


# CATEGORICAL ENCODING


def test_one_hot_encoding():
    dataframe = pd.DataFrame({
        "city": ["Pune", "Mumbai", "Pune"],
    })

    result, report = encode_categorical_values(
        dataframe,
        ["city"],
    )

    assert "city" not in result.columns
    assert "city_Pune" in result.columns
    assert "city_Mumbai" in result.columns
    assert report["strategy"] == "one_hot"


def test_label_encoding():
    dataframe = pd.DataFrame({
        "city": ["Pune", "Mumbai", "Pune"],
    })

    result, report = encode_categorical_values(
        dataframe,
        ["city"],
        EncodingStrategy.LABEL,
    )

    assert result["city"].nunique() == 2
    assert result["city"].isna().sum() == 0
    assert report["columns"]["city"]["category_count"] == 2


def test_encoding_preserves_missing_values():
    dataframe = pd.DataFrame({
        "city": ["Pune", None, "Mumbai"],
    })

    result, _ = encode_categorical_values(
        dataframe,
        ["city"],
    )

    assert result.isna().sum().sum() == 1


def test_label_encoding_preserves_missing_values():
    dataframe = pd.DataFrame({
        "city": ["Pune", None, "Mumbai"],
    })

    result, _ = encode_categorical_values(
        dataframe,
        ["city"],
        EncodingStrategy.LABEL,
    )

    assert result["city"].isna().sum() == 1


def test_encoding_preserves_original_dataframe():
    dataframe = pd.DataFrame({
        "city": ["Pune", "Mumbai"],
    })

    original = dataframe.copy(deep=True)

    encode_categorical_values(dataframe, ["city"])

    pd.testing.assert_frame_equal(dataframe, original)


def test_encoding_multiple_columns():
    dataframe = pd.DataFrame({
        "city": ["Pune", "Mumbai"],
        "department": ["Sales", "HR"],
    })

    result, report = encode_categorical_values(
        dataframe,
        ["city", "department"],
    )

    assert "city_Pune" in result.columns
    assert "department_Sales" in result.columns
    assert len(report["columns"]) == 2


def test_encoding_all_missing_column():
    dataframe = pd.DataFrame({
        "city": [None, None],
    })

    result, _ = encode_categorical_values(
        dataframe,
        ["city"],
    )

    assert len(result) == 2
    assert result.shape[1] == 0


def test_label_encoding_all_missing_column():
    dataframe = pd.DataFrame({
        "city": [None, None],
    })

    result, report = encode_categorical_values(
        dataframe,
        ["city"],
        EncodingStrategy.LABEL,
    )

    assert result["city"].isna().all()
    assert report["columns"]["city"]["category_count"] == 0


def test_encoding_empty_dataframe_with_columns():
    dataframe = pd.DataFrame({
        "city": pd.Series(dtype="object"),
    })

    result, _ = encode_categorical_values(
        dataframe,
        ["city"],
    )

    assert len(result) == 0


def test_encoding_rejects_unknown_column():
    dataframe = pd.DataFrame({"city": ["Pune"]})

    with pytest.raises(ValueError, match="Unknown columns"):
        encode_categorical_values(dataframe, ["country"])


def test_encoding_rejects_numeric_column():
    dataframe = pd.DataFrame({"salary": [100, 200]})

    with pytest.raises(ValueError, match="categorical text"):
        encode_categorical_values(dataframe, ["salary"])


def test_encoding_rejects_empty_selection():
    dataframe = pd.DataFrame({"city": ["Pune"]})

    with pytest.raises(ValueError, match="At least one"):
        encode_categorical_values(dataframe, [])


def test_encoding_rejects_duplicate_columns():
    dataframe = pd.DataFrame({"city": ["Pune"]})

    with pytest.raises(ValueError, match="Duplicate column selections"):
        encode_categorical_values(dataframe, ["city", "city"])


def test_encoding_rejects_duplicate_dataframe_columns():
    dataframe = pd.DataFrame(
        [["Pune", "Mumbai"]],
        columns=["city", "city"],
    )

    with pytest.raises(ValueError, match="Duplicate column names"):
        encode_categorical_values(dataframe, ["city"])


def test_encoding_rejects_invalid_strategy():
    dataframe = pd.DataFrame({"city": ["Pune"]})

    with pytest.raises(ValueError, match="Unsupported encoding"):
        encode_categorical_values(dataframe, ["city"], "invalid")


# NUMERIC SCALING


def test_min_max_scaling():
    dataframe = pd.DataFrame({
        "salary": [100, 200, 300],
    })

    result, report = scale_numeric_values(
        dataframe,
        ["salary"],
    )

    assert result["salary"].min() == pytest.approx(0.0)
    assert result["salary"].max() == pytest.approx(1.0)
    assert report["strategy"] == "min_max"


def test_standard_scaling():
    dataframe = pd.DataFrame({
        "salary": [100, 200, 300],
    })

    result, report = scale_numeric_values(
        dataframe,
        ["salary"],
        ScalingStrategy.STANDARD,
    )

    assert result["salary"].mean() == pytest.approx(0.0)
    assert result["salary"].std(ddof=0) == pytest.approx(1.0)
    assert report["strategy"] == "standard"


def test_scaling_preserves_missing_values():
    dataframe = pd.DataFrame({
        "salary": [100, None, 300],
    })

    result, _ = scale_numeric_values(dataframe, ["salary"])

    assert result["salary"].isna().sum() == 1


def test_scaling_preserves_original_dataframe():
    dataframe = pd.DataFrame({
        "salary": [100, 200, 300],
    })

    original = dataframe.copy(deep=True)

    scale_numeric_values(dataframe, ["salary"])

    pd.testing.assert_frame_equal(dataframe, original)


def test_scaling_multiple_columns():
    dataframe = pd.DataFrame({
        "salary": [100, 200, 300],
        "age": [20, 30, 40],
    })

    result, report = scale_numeric_values(
        dataframe,
        ["salary", "age"],
    )

    assert result["salary"].min() == pytest.approx(0.0)
    assert result["age"].max() == pytest.approx(1.0)
    assert len(report["columns"]) == 2


def test_scaling_constant_column():
    dataframe = pd.DataFrame({
        "score": [10, 10, 10],
    })

    result, report = scale_numeric_values(
        dataframe,
        ["score"],
    )

    assert result["score"].tolist() == [0.0, 0.0, 0.0]
    assert report["columns"]["score"]["constant_column"] is True


def test_scaling_rejects_unknown_column():
    dataframe = pd.DataFrame({"salary": [100, 200]})

    with pytest.raises(ValueError, match="Unknown columns"):
        scale_numeric_values(dataframe, ["age"])


def test_scaling_rejects_text_column():
    dataframe = pd.DataFrame({"city": ["Pune", "Mumbai"]})

    with pytest.raises(ValueError, match="must be numeric"):
        scale_numeric_values(dataframe, ["city"])


def test_scaling_rejects_boolean_column():
    dataframe = pd.DataFrame({"active": [True, False]})

    with pytest.raises(ValueError, match="must be numeric"):
        scale_numeric_values(dataframe, ["active"])


def test_scaling_rejects_infinite_values():
    dataframe = pd.DataFrame({
        "salary": [100.0, float("inf")],
    })

    with pytest.raises(ValueError, match="infinite values"):
        scale_numeric_values(dataframe, ["salary"])


def test_scaling_rejects_all_missing_column():
    dataframe = pd.DataFrame({
        "salary": [None, None],
    })

    with pytest.raises(ValueError, match="no values to scale"):
        scale_numeric_values(dataframe, ["salary"])


def test_scaling_rejects_empty_selection():
    dataframe = pd.DataFrame({"salary": [100, 200]})

    with pytest.raises(ValueError, match="At least one"):
        scale_numeric_values(dataframe, [])


def test_scaling_rejects_duplicate_selection():
    dataframe = pd.DataFrame({"salary": [100, 200]})

    with pytest.raises(ValueError, match="Duplicate column selections"):
        scale_numeric_values(dataframe, ["salary", "salary"])


def test_scaling_rejects_duplicate_dataframe_columns():
    dataframe = pd.DataFrame(
        [[100, 200]],
        columns=["salary", "salary"],
    )

    with pytest.raises(ValueError, match="Duplicate column names"):
        scale_numeric_values(dataframe, ["salary"])


def test_scaling_rejects_invalid_strategy():
    dataframe = pd.DataFrame({"salary": [100, 200]})

    with pytest.raises(ValueError, match="Unsupported scaling"):
        scale_numeric_values(dataframe, ["salary"], "invalid")


def test_scaling_empty_dataframe_with_columns():
    dataframe = pd.DataFrame({
        "salary": pd.Series(dtype="float64"),
    })

    with pytest.raises(ValueError, match="no values to scale"):
        scale_numeric_values(dataframe, ["salary"])


# DATE/TIME FEATURE ENGINEERING


def test_extract_year():
    dataframe = pd.DataFrame({
        "date": ["2025-03-15", "2026-06-20"],
    })

    result, report = extract_datetime_features(
        dataframe,
        ["date"],
        [DateTimeFeature.YEAR],
    )

    assert result["date_year"].tolist() == [2025, 2026]
    assert report["columns"]["date"]["valid_values"] == 2


def test_extract_month():
    dataframe = pd.DataFrame({
        "date": ["2025-03-15", "2025-11-20"],
    })

    result, _ = extract_datetime_features(
        dataframe,
        ["date"],
        [DateTimeFeature.MONTH],
    )

    assert result["date_month"].tolist() == [3, 11]


def test_extract_day():
    dataframe = pd.DataFrame({
        "date": ["2025-03-15", "2025-06-20"],
    })

    result, _ = extract_datetime_features(
        dataframe,
        ["date"],
        [DateTimeFeature.DAY],
    )

    assert result["date_day"].tolist() == [15, 20]


def test_extract_quarter():
    dataframe = pd.DataFrame({
        "date": [
            "2025-01-15",
            "2025-04-15",
            "2025-07-15",
            "2025-10-15",
        ],
    })

    result, _ = extract_datetime_features(
        dataframe,
        ["date"],
        [DateTimeFeature.QUARTER],
    )

    assert result["date_quarter"].tolist() == [1, 2, 3, 4]


def test_extract_day_of_week():
    dataframe = pd.DataFrame({
        "date": ["2025-12-22", "2025-12-23"],
    })

    result, _ = extract_datetime_features(
        dataframe,
        ["date"],
        [DateTimeFeature.DAY_OF_WEEK],
    )

    assert result["date_day_of_week"].tolist() == [0, 1]


def test_extract_weekend():
    dataframe = pd.DataFrame({
        "date": ["2025-12-20", "2025-12-21", "2025-12-22"],
    })

    result, _ = extract_datetime_features(
        dataframe,
        ["date"],
        [DateTimeFeature.IS_WEEKEND],
    )

    assert result["date_is_weekend"].tolist() == [
        True,
        True,
        False,
    ]


def test_extract_hour():
    dataframe = pd.DataFrame({
        "date": ["2025-03-15 14:30:45"],
    })

    result, _ = extract_datetime_features(
        dataframe,
        ["date"],
        [DateTimeFeature.HOUR],
    )

    assert result["date_hour"].tolist() == [14]


def test_extract_minute():
    dataframe = pd.DataFrame({
        "date": ["2025-03-15 14:30:45"],
    })

    result, _ = extract_datetime_features(
        dataframe,
        ["date"],
        [DateTimeFeature.MINUTE],
    )

    assert result["date_minute"].tolist() == [30]


def test_extract_second():
    dataframe = pd.DataFrame({
        "date": ["2025-03-15 14:30:45"],
    })

    result, _ = extract_datetime_features(
        dataframe,
        ["date"],
        [DateTimeFeature.SECOND],
    )

    assert result["date_second"].tolist() == [45]


def test_extract_all_datetime_features():
    dataframe = pd.DataFrame({
        "date": ["2025-12-20 14:30:45"],
    })

    result, report = extract_datetime_features(
        dataframe,
        ["date"],
    )

    assert len(report["columns"]["date"]["created_columns"]) == 9
    assert result["date_year"].iloc[0] == 2025
    assert result["date_quarter"].iloc[0] == 4
    assert result["date_is_weekend"].iloc[0]


def test_extract_datetime_features_multiple_columns():
    dataframe = pd.DataFrame({
        "created_at": ["2025-01-01"],
        "updated_at": ["2025-02-01"],
    })

    result, report = extract_datetime_features(
        dataframe,
        ["created_at", "updated_at"],
        [DateTimeFeature.YEAR],
    )

    assert result["created_at_year"].iloc[0] == 2025
    assert result["updated_at_year"].iloc[0] == 2025
    assert len(report["columns"]) == 2


def test_extract_datetime_features_preserves_missing_values():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01", None],
    })

    result, _ = extract_datetime_features(
        dataframe,
        ["date"],
        [DateTimeFeature.YEAR],
    )

    assert result["date_year"].isna().sum() == 1


def test_extract_datetime_features_handles_invalid_dates():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01", "invalid-date"],
    })

    result, report = extract_datetime_features(
        dataframe,
        ["date"],
        [DateTimeFeature.YEAR],
    )

    assert result["date_year"].iloc[0] == 2025
    assert pd.isna(result["date_year"].iloc[1])
    assert report["columns"]["date"]["invalid_values"] == 1


def test_extract_datetime_features_handles_all_missing_values():
    dataframe = pd.DataFrame({
        "date": [None, None],
    })

    result, report = extract_datetime_features(
        dataframe,
        ["date"],
        [DateTimeFeature.YEAR],
    )

    assert result["date_year"].isna().all()
    assert report["columns"]["date"]["valid_values"] == 0


def test_extract_datetime_features_preserves_original_dataframe():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01", "2025-02-01"],
    })

    original = dataframe.copy(deep=True)

    extract_datetime_features(
        dataframe,
        ["date"],
        [DateTimeFeature.YEAR],
    )

    pd.testing.assert_frame_equal(dataframe, original)


def test_extract_datetime_features_rejects_unknown_column():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01"],
    })

    with pytest.raises(ValueError, match="Unknown columns"):
        extract_datetime_features(dataframe, ["created_at"])


def test_extract_datetime_features_rejects_empty_selection():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01"],
    })

    with pytest.raises(ValueError, match="At least one column"):
        extract_datetime_features(dataframe, [])


def test_extract_datetime_features_rejects_empty_features():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01"],
    })

    with pytest.raises(ValueError, match="At least one date/time feature"):
        extract_datetime_features(dataframe, ["date"], [])


def test_extract_datetime_features_rejects_invalid_feature():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01"],
    })

    with pytest.raises(ValueError, match="Unsupported date/time feature"):
        extract_datetime_features(
            dataframe,
            ["date"],
            ["invalid"],
        )


def test_extract_datetime_features_rejects_numeric_column():
    dataframe = pd.DataFrame({
        "date": [20250101, 20250201],
    })

    with pytest.raises(ValueError, match="not numeric"):
        extract_datetime_features(dataframe, ["date"])


def test_extract_datetime_features_rejects_existing_output_column():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01"],
        "date_year": [2025],
    })

    with pytest.raises(ValueError, match="already exist"):
        extract_datetime_features(
            dataframe,
            ["date"],
            [DateTimeFeature.YEAR],
        )


def test_extract_datetime_features_rejects_duplicate_dataframe_columns():
    dataframe = pd.DataFrame(
        [["2025-01-01", "2025-02-01"]],
        columns=["date", "date"],
    )

    with pytest.raises(ValueError, match="Duplicate column names"):
        extract_datetime_features(dataframe, ["date"])


def test_extract_datetime_features_rejects_duplicate_features():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01"],
    })

    with pytest.raises(ValueError, match="Duplicate date/time features"):
        extract_datetime_features(
            dataframe,
            ["date"],
            [DateTimeFeature.YEAR, DateTimeFeature.YEAR],
        )


def test_extract_datetime_features_rejects_duplicate_columns():
    dataframe = pd.DataFrame({
        "date": ["2025-01-01"],
    })

    with pytest.raises(ValueError, match="Duplicate column selections"):
        extract_datetime_features(dataframe, ["date", "date"])


# DATE DIFFERENCE


def test_calculate_date_difference_in_days():
    dataframe = pd.DataFrame({
        "start": ["2025-01-01"],
        "end": ["2025-01-11"],
    })

    result, report = calculate_date_difference(
        dataframe,
        "start",
        "end",
    )

    assert result["date_difference"].iloc[0] == 10
    assert report["unit"] == "days"


def test_calculate_date_difference_in_hours():
    dataframe = pd.DataFrame({
        "start": ["2025-01-01 10:00:00"],
        "end": ["2025-01-01 15:00:00"],
    })

    result, _ = calculate_date_difference(
        dataframe,
        "start",
        "end",
        DateDifferenceUnit.HOURS,
    )

    assert result["date_difference"].iloc[0] == 5


def test_calculate_date_difference_in_minutes():
    dataframe = pd.DataFrame({
        "start": ["2025-01-01 10:00:00"],
        "end": ["2025-01-01 10:30:00"],
    })

    result, _ = calculate_date_difference(
        dataframe,
        "start",
        "end",
        DateDifferenceUnit.MINUTES,
    )

    assert result["date_difference"].iloc[0] == 30


def test_calculate_date_difference_in_seconds():
    dataframe = pd.DataFrame({
        "start": ["2025-01-01 10:00:00"],
        "end": ["2025-01-01 10:00:45"],
    })

    result, _ = calculate_date_difference(
        dataframe,
        "start",
        "end",
        DateDifferenceUnit.SECONDS,
    )

    assert result["date_difference"].iloc[0] == 45


def test_calculate_date_difference_preserves_missing_values():
    dataframe = pd.DataFrame({
        "start": ["2025-01-01", None],
        "end": ["2025-01-11", "2025-02-01"],
    })

    result, report = calculate_date_difference(
        dataframe,
        "start",
        "end",
    )

    assert result["date_difference"].isna().sum() == 1
    assert report["missing_values"] == 1


def test_calculate_date_difference_handles_invalid_dates():
    dataframe = pd.DataFrame({
        "start": ["2025-01-01", "invalid"],
        "end": ["2025-01-11", "2025-02-01"],
    })

    result, report = calculate_date_difference(
        dataframe,
        "start",
        "end",
    )

    assert result["date_difference"].iloc[0] == 10
    assert pd.isna(result["date_difference"].iloc[1])
    assert report["invalid_start_values"] == 1


def test_calculate_date_difference_preserves_original_dataframe():
    dataframe = pd.DataFrame({
        "start": ["2025-01-01"],
        "end": ["2025-01-11"],
    })

    original = dataframe.copy(deep=True)

    calculate_date_difference(dataframe, "start", "end")

    pd.testing.assert_frame_equal(dataframe, original)


def test_calculate_date_difference_rejects_unknown_column():
    dataframe = pd.DataFrame({
        "start": ["2025-01-01"],
        "end": ["2025-01-11"],
    })

    with pytest.raises(ValueError, match="Unknown column"):
        calculate_date_difference(dataframe, "start", "finish")


def test_calculate_date_difference_rejects_same_column():
    dataframe = pd.DataFrame({
        "start": ["2025-01-01"],
    })

    with pytest.raises(ValueError, match="must be different"):
        calculate_date_difference(dataframe, "start", "start")


def test_calculate_date_difference_rejects_existing_output_column():
    dataframe = pd.DataFrame({
        "start": ["2025-01-01"],
        "end": ["2025-01-11"],
        "date_difference": [10],
    })

    with pytest.raises(ValueError, match="already exists"):
        calculate_date_difference(dataframe, "start", "end")


def test_calculate_date_difference_rejects_invalid_unit():
    dataframe = pd.DataFrame({
        "start": ["2025-01-01"],
        "end": ["2025-01-11"],
    })

    with pytest.raises(ValueError, match="Unsupported date difference unit"):
        calculate_date_difference(
            dataframe,
            "start",
            "end",
            "months",
        )


def test_calculate_date_difference_supports_negative_difference():
    dataframe = pd.DataFrame({
        "start": ["2025-01-11"],
        "end": ["2025-01-01"],
    })

    result, _ = calculate_date_difference(
        dataframe,
        "start",
        "end",
    )

    assert result["date_difference"].iloc[0] == -10