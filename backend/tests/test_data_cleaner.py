import pandas as pd

from backend.app.services.data_processing.cleaner import (
    MissingValueStrategy,
    clean_missing_values,
    DuplicateStrategy,
    clean_duplicate_rows,
    clean_text_values,
    TextCleaningStrategy,
    detect_outliers,
    OutlierDetectionMethod,
    treat_outliers,
    OutlierTreatmentStrategy,
)

from backend.app.services.data_processing.type_converter import (
    DataTypeTarget,
    convert_data_types,
)


def test_clean_missing_values_with_mean():
    dataframe = pd.DataFrame({
        "salary": [10000, None, 20000, 30000],
    })

    cleaned, report = clean_missing_values(
        dataframe,
        {"salary": MissingValueStrategy.MEAN},
    )

    assert cleaned["salary"].isna().sum() == 0
    assert cleaned.loc[1, "salary"] == 20000
    assert report["total_values_filled"] == 1
    assert dataframe["salary"].isna().sum() == 1

def test_clean_missing_values_with_median():
    dataframe = pd.DataFrame({
        "age": [20, 25, None, 35, 100],
    })

    cleaned, report = clean_missing_values(
        dataframe,
        {"age": MissingValueStrategy.MEDIAN},
    )

    assert cleaned.loc[2, "age"] == 30
    assert cleaned["age"].isna().sum() == 0
    assert report["columns"]["age"]["strategy"] == "median"
    assert report["total_values_filled"] == 1

def test_clean_missing_values_with_mode():
    dataframe = pd.DataFrame({
        "department": ["IT", "HR", None, "IT", "IT", "HR"],
    })

    cleaned, report = clean_missing_values(
        dataframe,
        {"department": MissingValueStrategy.MODE},
    )

    assert cleaned.loc[2, "department"] == "IT"
    assert cleaned["department"].isna().sum() == 0
    assert report["total_values_filled"] == 1

def test_clean_missing_values_with_constant():
    dataframe = pd.DataFrame({
        "city": ["Pune", None, "Mumbai", None],
    })

    cleaned, report = clean_missing_values(
        dataframe,
        {"city": MissingValueStrategy.CONSTANT},
        constant_values={"city": "Unknown"},
    )

    assert cleaned["city"].tolist() == [
        "Pune",
        "Unknown",
        "Mumbai",
        "Unknown",
    ]
    assert report["total_values_filled"] == 2
    assert dataframe["city"].isna().sum() == 2

def test_clean_missing_values_with_drop():
    dataframe = pd.DataFrame({
        "name": ["Amit", None, "Riya", "Neha"],
        "age": [22, 25, None, 24],
    })

    cleaned, report = clean_missing_values(
        dataframe,
        {"name": MissingValueStrategy.DROP},
    )

    assert len(cleaned) == 3
    assert cleaned["name"].isna().sum() == 0
    assert report["total_rows_removed"] == 1
    assert report["total_values_filled"] == 0
    assert len(dataframe) == 4

def test_clean_missing_values_with_keep():
    dataframe = pd.DataFrame({
        "salary": [10000, None, 20000],
    })

    cleaned, report = clean_missing_values(
        dataframe,
        {"salary": MissingValueStrategy.KEEP},
    )

    assert cleaned["salary"].isna().sum() == 1
    assert report["columns"]["salary"]["missing_before"] == 1
    assert report["columns"]["salary"]["missing_after"] == 1
    assert report["total_values_filled"] == 0
    assert report["total_rows_removed"] == 0

import pytest


def test_clean_missing_values_with_invalid_strategy():
    dataframe = pd.DataFrame({
        "salary": [10000, None, 20000],
    })

    with pytest.raises(
        ValueError,
        match="Unsupported missing-value strategy",
    ):
        clean_missing_values(
            dataframe,
            {"salary": "invalid"},
        )
def test_clean_missing_values_with_all_null_numeric_column():
    dataframe = pd.DataFrame({
        "salary": [None, None, None],
    })

    with pytest.raises(
        ValueError,
        match="all-missing column",
    ):
        clean_missing_values(
            dataframe,
            {"salary": MissingValueStrategy.MEAN},
        )

    assert dataframe["salary"].isna().all()

def test_clean_missing_values_with_unknown_column():
    dataframe = pd.DataFrame({
        "salary": [10000, None, 20000],
    })

    with pytest.raises(
        ValueError,
        match="Unknown columns in cleaning strategies",
    ):
        clean_missing_values(
            dataframe,
            {"department": MissingValueStrategy.MODE},
        )

def test_clean_missing_values_with_duplicate_column_names():
    dataframe = pd.DataFrame(
        [[10000, 20000]],
        columns=["salary", "salary"],
    )

    with pytest.raises(
        ValueError,
        match="unique column names",
    ):
        clean_missing_values(
            dataframe,
            {"salary": MissingValueStrategy.MEAN},
        )

def test_clean_missing_values_rejects_boolean_mean():
    dataframe = pd.DataFrame({
        "is_active": pd.Series(
            [True, None, False],
            dtype="boolean",
        ),
    })

    with pytest.raises(
        ValueError,
        match="numeric non-Boolean column",
    ):
        clean_missing_values(
            dataframe,
            {"is_active": MissingValueStrategy.MEAN},
        )

def test_clean_missing_values_with_multiple_strategies():
    dataframe = pd.DataFrame({
        "salary": [10000, None, 30000],
        "department": ["IT", None, "IT"],
        "city": ["Pune", None, "Mumbai"],
    })

    cleaned, report = clean_missing_values(
        dataframe,
        {
            "salary": MissingValueStrategy.MEAN,
            "department": MissingValueStrategy.MODE,
            "city": MissingValueStrategy.CONSTANT,
        },
        constant_values={"city": "Unknown"},
    )

    assert cleaned["salary"].tolist() == [10000, 20000, 30000]
    assert cleaned["department"].tolist() == ["IT", "IT", "IT"]
    assert cleaned["city"].tolist() == ["Pune", "Unknown", "Mumbai"]

    assert report["total_values_filled"] == 3
    assert report["total_rows_removed"] == 0

def test_clean_missing_values_with_empty_dataframe():
    dataframe = pd.DataFrame({
        "salary": pd.Series(dtype="float64"),
    })

    cleaned, report = clean_missing_values(
        dataframe,
        {"salary": MissingValueStrategy.MEAN},
    )

    assert cleaned.empty
    assert list(cleaned.columns) == ["salary"]
    assert report["total_values_filled"] == 0
    assert report["total_rows_removed"] == 0

def test_clean_missing_values_preserves_original_dataframe():
    dataframe = pd.DataFrame({
        "salary": [10000, None, 30000],
        "department": ["IT", None, "HR"],
    })

    original = dataframe.copy(deep=True)

    cleaned, report = clean_missing_values(
        dataframe,
        {
            "salary": MissingValueStrategy.MEAN,
            "department": MissingValueStrategy.CONSTANT,
        },
        constant_values={"department": "Unknown"},
    )

    pd.testing.assert_frame_equal(dataframe, original)

    assert cleaned["salary"].isna().sum() == 0
    assert cleaned["department"].isna().sum() == 0
    assert report["total_values_filled"] == 2

def test_clean_duplicate_rows_with_drop():
    dataframe = pd.DataFrame({
        "employee_id": [101, 102, 102, 103, 103],
        "department": ["IT", "HR", "HR", "Sales", "Sales"],
    })

    cleaned, report = clean_duplicate_rows(
        dataframe,
        DuplicateStrategy.DROP,
    )

    assert len(cleaned) == 3
    assert cleaned["employee_id"].tolist() == [101, 102, 103]
    assert report["duplicate_rows_detected"] == 2
    assert report["duplicate_rows_removed"] == 2
    assert report["total_rows_before"] == 5
    assert report["total_rows_after"] == 3

    assert len(dataframe) == 5

def test_clean_duplicate_rows_with_keep():
    dataframe = pd.DataFrame({
        "employee_id": [101, 102, 102, 103],
        "department": ["IT", "HR", "HR", "Sales"],
    })

    cleaned, report = clean_duplicate_rows(
        dataframe,
        DuplicateStrategy.KEEP,
    )

    assert len(cleaned) == 4
    assert report["duplicate_rows_detected"] == 1
    assert report["duplicate_rows_removed"] == 0
    assert report["total_rows_before"] == 4
    assert report["total_rows_after"] == 4

    pd.testing.assert_frame_equal(cleaned, dataframe)

def test_clean_duplicate_rows_with_invalid_strategy():
    dataframe = pd.DataFrame({
        "employee_id": [101, 102, 102],
    })

    with pytest.raises(
        ValueError,
        match="Unsupported duplicate-row cleaning strategy",
    ):
        clean_duplicate_rows(dataframe, "invalid")

def test_clean_duplicate_rows_with_empty_dataframe():
    dataframe = pd.DataFrame({
        "employee_id": pd.Series(dtype="int64"),
        "department": pd.Series(dtype="object"),
    })

    cleaned, report = clean_duplicate_rows(dataframe)

    assert cleaned.empty
    assert list(cleaned.columns) == ["employee_id", "department"]
    assert report["duplicate_rows_detected"] == 0
    assert report["duplicate_rows_removed"] == 0
    assert report["total_rows_before"] == 0
    assert report["total_rows_after"] == 0

def test_clean_duplicate_rows_preserves_original_dataframe():
    dataframe = pd.DataFrame({
        "employee_id": [101, 102, 102, 103],
        "department": ["IT", "HR", "HR", "Sales"],
    })

    original = dataframe.copy(deep=True)

    cleaned, report = clean_duplicate_rows(dataframe)

    pd.testing.assert_frame_equal(dataframe, original)

    assert len(cleaned) == 3
    assert report["duplicate_rows_removed"] == 1

def test_clean_duplicate_rows_with_missing_values():
    dataframe = pd.DataFrame({
        "employee_id": [101, 102, 102, 103],
        "department": ["IT", None, None, "Sales"],
    })

    cleaned, report = clean_duplicate_rows(dataframe)

    assert len(cleaned) == 3
    assert report["duplicate_rows_detected"] == 1
    assert report["duplicate_rows_removed"] == 1
    assert cleaned["employee_id"].tolist() == [101, 102, 103]

def test_clean_duplicate_rows_checks_all_columns():
    dataframe = pd.DataFrame({
        "employee_id": [101, 102, 102],
        "department": ["IT", "HR", "Sales"],
    })

    cleaned, report = clean_duplicate_rows(dataframe)

    assert len(cleaned) == 3
    assert report["duplicate_rows_detected"] == 0
    assert report["duplicate_rows_removed"] == 0

def test_clean_duplicate_rows_with_multiple_duplicate_groups():
    dataframe = pd.DataFrame({
        "id": [1, 1, 2, 2, 3, 4, 4],
        "name": ["A", "A", "B", "B", "C", "D", "D"],
    })

    cleaned, report = clean_duplicate_rows(dataframe)

    assert len(cleaned) == 4
    assert report["duplicate_rows_detected"] == 3
    assert report["duplicate_rows_removed"] == 3


def test_clean_duplicate_rows_with_single_row():
    dataframe = pd.DataFrame({
        "id": [1],
        "name": ["A"],
    })

    cleaned, report = clean_duplicate_rows(dataframe)

    assert len(cleaned) == 1
    assert report["duplicate_rows_detected"] == 0
    assert report["duplicate_rows_removed"] == 0


def test_clean_duplicate_rows_with_no_columns():
    dataframe = pd.DataFrame()

    cleaned, report = clean_duplicate_rows(dataframe)

    assert cleaned.empty
    assert report["duplicate_rows_detected"] == 0
    assert report["duplicate_rows_removed"] == 0
    assert report["total_rows_before"] == 0
    assert report["total_rows_after"] == 0


def test_clean_duplicate_rows_with_duplicate_index():
    dataframe = pd.DataFrame(
        {"id": [1, 2, 2, 3]},
        index=[0, 1, 1, 2],
    )

    cleaned, report = clean_duplicate_rows(dataframe)

    assert len(cleaned) == 3
    assert report["duplicate_rows_detected"] == 1
    assert report["duplicate_rows_removed"] == 1


def test_clean_duplicate_rows_preserves_first_occurrence():
    dataframe = pd.DataFrame({
        "id": [1, 2, 2],
        "name": ["A", "First", "First"],
    })

    cleaned, report = clean_duplicate_rows(dataframe)

    assert cleaned["name"].tolist() == ["A", "First"]
    assert report["duplicate_rows_detected"] == 1
    assert report["duplicate_rows_removed"] == 1

def test_clean_text_values_with_trim():
    dataframe = pd.DataFrame({
        "name": ["  Alice  ", " Bob", "Charlie  "],
    })

    cleaned, report = clean_text_values(
        dataframe,
        {"name": TextCleaningStrategy.TRIM},
    )

    assert cleaned["name"].tolist() == ["Alice", "Bob", "Charlie"]
    assert report["columns"]["name"]["values_modified"] == 3


def test_clean_text_values_with_normalize_case():
    dataframe = pd.DataFrame({
        "name": ["ALICE", "Bob", "CHARLIE"],
    })

    cleaned, report = clean_text_values(
        dataframe,
        {"name": TextCleaningStrategy.NORMALIZE_CASE},
    )

    assert cleaned["name"].tolist() == ["alice", "bob", "charlie"]
    assert report["total_values_modified"] == 3


def test_clean_text_values_with_standardize():
    dataframe = pd.DataFrame({
        "name": ["  ALICE   SMITH  ", " Bob  Jones ", "CHARLIE"],
    })

    cleaned, report = clean_text_values(
        dataframe,
        {"name": TextCleaningStrategy.STANDARDIZE},
    )

    assert cleaned["name"].tolist() == [
        "alice smith",
        "bob jones",
        "charlie",
    ]
    assert report["total_values_modified"] == 3


def test_clean_text_values_with_keep():
    dataframe = pd.DataFrame({
        "name": [" Alice ", "BOB"],
    })

    cleaned, report = clean_text_values(
        dataframe,
        {"name": TextCleaningStrategy.KEEP},
    )

    pd.testing.assert_frame_equal(cleaned, dataframe)
    assert report["total_values_modified"] == 0


def test_clean_text_values_preserves_missing_values():
    dataframe = pd.DataFrame({
        "name": [" Alice ", None, " BOB "],
    })

    cleaned, report = clean_text_values(
        dataframe,
        {"name": TextCleaningStrategy.STANDARDIZE},
    )

    assert cleaned["name"].iloc[0] == "alice"
    assert pd.isna(cleaned["name"].iloc[1])
    assert cleaned["name"].iloc[2] == "bob"
    assert report["columns"]["name"]["missing_values"] == 1


def test_clean_text_values_with_invalid_strategy():
    dataframe = pd.DataFrame({"name": ["Alice"]})

    with pytest.raises(ValueError, match="Unsupported text cleaning strategy"):
        clean_text_values(dataframe, {"name": "invalid"})


def test_clean_text_values_with_unknown_column():
    dataframe = pd.DataFrame({"name": ["Alice"]})

    with pytest.raises(ValueError, match="Unknown columns"):
        clean_text_values(
            dataframe,
            {"unknown": TextCleaningStrategy.TRIM},
        )


def test_clean_text_values_rejects_numeric_column():
    dataframe = pd.DataFrame({"salary": [50000, 60000]})

    with pytest.raises(ValueError, match="requires a text column"):
        clean_text_values(
            dataframe,
            {"salary": TextCleaningStrategy.TRIM},
        )


def test_clean_text_values_rejects_duplicate_column_names():
    dataframe = pd.DataFrame(
        [[" Alice ", " Bob"]],
        columns=["name", "name"],
    )

    with pytest.raises(ValueError, match="unique column names"):
        clean_text_values(
            dataframe,
            {"name": TextCleaningStrategy.TRIM},
        )


def test_clean_text_values_preserves_original_dataframe():
    dataframe = pd.DataFrame({
        "name": [" Alice ", "BOB"],
    })

    original = dataframe.copy(deep=True)

    cleaned, report = clean_text_values(
        dataframe,
        {"name": TextCleaningStrategy.STANDARDIZE},
    )

    pd.testing.assert_frame_equal(dataframe, original)
    assert cleaned["name"].tolist() == ["alice", "bob"]


def test_clean_text_values_with_multiple_columns():
    dataframe = pd.DataFrame({
        "name": [" ALICE ", " BOB "],
        "city": ["PUNE", "MUMBAI"],
    })

    cleaned, report = clean_text_values(
        dataframe,
        {
            "name": TextCleaningStrategy.TRIM,
            "city": TextCleaningStrategy.NORMALIZE_CASE,
        },
    )

    assert cleaned["name"].tolist() == ["ALICE", "BOB"]
    assert cleaned["city"].tolist() == ["pune", "mumbai"]
    assert report["total_values_modified"] == 4


def test_clean_text_values_with_empty_dataframe():
    dataframe = pd.DataFrame({
        "name": pd.Series(dtype="object"),
    })

    cleaned, report = clean_text_values(
        dataframe,
        {"name": TextCleaningStrategy.TRIM},
    )

    assert cleaned.empty
    assert report["total_values_modified"] == 0


def test_clean_text_values_with_empty_strategy_dictionary():
    dataframe = pd.DataFrame({"name": [" Alice "]})

    cleaned, report = clean_text_values(dataframe, {})

    pd.testing.assert_frame_equal(cleaned, dataframe)
    assert report["total_values_modified"] == 0

def test_detect_outliers_with_iqr():
    dataframe = pd.DataFrame({
        "salary": [10, 12, 13, 14, 15, 16, 100],
    })

    mask, report = detect_outliers(
        dataframe,
        ["salary"],
        OutlierDetectionMethod.IQR,
    )

    assert mask.tolist() == [False, False, False, False, False, False, True]
    assert report["columns"]["salary"]["outlier_count"] == 1
    assert report["total_outlier_cells"] == 1
    assert report["rows_with_outliers"] == 1


def test_detect_outliers_with_z_score():
    dataframe = pd.DataFrame({
        "salary": [10, 11, 10, 12, 11, 10, 100],
    })

    mask, report = detect_outliers(
        dataframe,
        ["salary"],
        OutlierDetectionMethod.Z_SCORE,
        z_score_threshold=1.5,
    )

    assert mask.tolist() == [
        False, False, False, False, False, False, True
    ]
    assert report["columns"]["salary"]["outlier_count"] == 1


def test_detect_outliers_with_no_outliers():
    dataframe = pd.DataFrame({
        "salary": [10, 11, 12, 13, 14],
    })

    mask, report = detect_outliers(dataframe, ["salary"])

    assert not mask.any()
    assert report["total_outlier_cells"] == 0
    assert report["rows_with_outliers"] == 0


def test_detect_outliers_with_missing_values():
    dataframe = pd.DataFrame({
        "salary": [10, 12, None, 14, 15, 16, 100],
    })

    mask, report = detect_outliers(dataframe, ["salary"])

    assert mask.tolist() == [
        False, False, False, False, False, False, True
    ]


def test_detect_outliers_with_infinite_values():
    dataframe = pd.DataFrame({
        "salary": [10, 12, 13, 14, 15, 16, float("inf")],
    })

    mask, report = detect_outliers(dataframe, ["salary"])

    assert mask.iloc[-1]
    assert report["columns"]["salary"]["outlier_count"] == 1


def test_detect_outliers_with_constant_column():
    dataframe = pd.DataFrame({
        "salary": [100, 100, 100, 100],
    })

    mask, report = detect_outliers(
        dataframe,
        ["salary"],
        OutlierDetectionMethod.Z_SCORE,
    )

    assert not mask.any()
    assert report["columns"]["salary"]["outlier_count"] == 0


def test_detect_outliers_with_multiple_columns():
    dataframe = pd.DataFrame({
        "salary": [10, 12, 13, 14, 15, 16, 100],
        "age": [20, 21, 22, 23, 24, 25, 26],
    })

    mask, report = detect_outliers(
        dataframe,
        ["salary", "age"],
    )

    assert report["columns"]["salary"]["outlier_count"] == 1
    assert report["columns"]["age"]["outlier_count"] == 0
    assert report["rows_with_outliers"] == 1


def test_detect_outliers_with_invalid_method():
    dataframe = pd.DataFrame({"salary": [10, 20, 30]})

    with pytest.raises(ValueError, match="Unsupported outlier detection method"):
        detect_outliers(dataframe, ["salary"], "invalid")


def test_detect_outliers_with_unknown_column():
    dataframe = pd.DataFrame({"salary": [10, 20, 30]})

    with pytest.raises(ValueError, match="Unknown columns"):
        detect_outliers(dataframe, ["unknown"])


def test_detect_outliers_rejects_non_numeric_column():
    dataframe = pd.DataFrame({"name": ["Alice", "Bob"]})

    with pytest.raises(ValueError, match="numeric"):
        detect_outliers(dataframe, ["name"])


def test_detect_outliers_rejects_boolean_column():
    dataframe = pd.DataFrame({"active": [True, False, True]})

    with pytest.raises(ValueError, match="non-Boolean"):
        detect_outliers(dataframe, ["active"])


def test_detect_outliers_rejects_empty_column_selection():
    dataframe = pd.DataFrame({"salary": [10, 20, 30]})

    with pytest.raises(ValueError, match="At least one column"):
        detect_outliers(dataframe, [])


def test_detect_outliers_rejects_invalid_iqr_multiplier():
    dataframe = pd.DataFrame({"salary": [10, 20, 30]})

    with pytest.raises(ValueError, match="IQR multiplier"):
        detect_outliers(dataframe, ["salary"], iqr_multiplier=0)


def test_detect_outliers_rejects_invalid_z_score_threshold():
    dataframe = pd.DataFrame({"salary": [10, 20, 30]})

    with pytest.raises(ValueError, match="Z-score threshold"):
        detect_outliers(
            dataframe,
            ["salary"],
            z_score_threshold=0,
        )


def test_detect_outliers_with_duplicate_column_names():
    dataframe = pd.DataFrame(
        [[10, 20]],
        columns=["salary", "salary"],
    )

    with pytest.raises(ValueError, match="unique column names"):
        detect_outliers(dataframe, ["salary"])


def test_detect_outliers_preserves_original_dataframe():
    dataframe = pd.DataFrame({
        "salary": [10, 12, 13, 14, 15, 16, 100],
    })

    original = dataframe.copy(deep=True)

    detect_outliers(dataframe, ["salary"])

    pd.testing.assert_frame_equal(dataframe, original)


def test_detect_outliers_with_all_missing_values():
    dataframe = pd.DataFrame({
        "salary": [None, None, None],
    })

    mask, report = detect_outliers(dataframe, ["salary"])

    assert not mask.any()
    assert report["columns"]["salary"]["outlier_count"] == 0


def test_treat_outliers_with_keep():
    dataframe = pd.DataFrame({
        "salary": [10, 12, 13, 14, 15, 16, 100],
    })

    cleaned, report = treat_outliers(
        dataframe,
        ["salary"],
        strategy=OutlierTreatmentStrategy.KEEP,
    )

    pd.testing.assert_frame_equal(cleaned, dataframe)
    assert report["total_outlier_cells_detected"] == 1
    assert report["total_outlier_cells_treated"] == 0
    assert report["rows_removed"] == 0


def test_treat_outliers_with_drop():
    dataframe = pd.DataFrame({
        "salary": [10, 12, 13, 14, 15, 16, 100],
    })

    cleaned, report = treat_outliers(
        dataframe,
        ["salary"],
        strategy=OutlierTreatmentStrategy.DROP,
    )

    assert cleaned["salary"].tolist() == [10, 12, 13, 14, 15, 16]
    assert report["rows_removed"] == 1
    assert report["total_outlier_cells_treated"] == 0
    assert report["total_rows_after"] == 6


def test_treat_outliers_with_cap():
    dataframe = pd.DataFrame({
        "salary": [10, 12, 13, 14, 15, 16, 100],
    })

    cleaned, report = treat_outliers(
        dataframe,
        ["salary"],
        strategy=OutlierTreatmentStrategy.CAP,
    )

    assert cleaned["salary"].max() < 100
    assert cleaned["salary"].min() == 10
    assert report["total_outlier_cells_detected"] == 1
    assert report["total_outlier_cells_treated"] == 1
    assert report["rows_removed"] == 0


def test_treat_outliers_with_z_score_cap():
    dataframe = pd.DataFrame({
        "salary": [10, 11, 10, 12, 11, 10, 100],
    })

    cleaned, report = treat_outliers(
        dataframe,
        ["salary"],
        method=OutlierDetectionMethod.Z_SCORE,
        strategy=OutlierTreatmentStrategy.CAP,
        z_score_threshold=1.5,
    )

    assert cleaned["salary"].max() < 100
    assert report["total_outlier_cells_treated"] == 1


def test_treat_outliers_with_multiple_columns():
    dataframe = pd.DataFrame({
        "salary": [10, 12, 13, 14, 15, 16, 100],
        "age": [20, 21, 22, 23, 24, 25, 26],
    })

    cleaned, report = treat_outliers(
        dataframe,
        ["salary", "age"],
        strategy=OutlierTreatmentStrategy.CAP,
    )

    assert cleaned["salary"].max() < 100
    assert cleaned["age"].tolist() == [20, 21, 22, 23, 24, 25, 26]
    assert report["total_outlier_cells_treated"] == 1


def test_treat_outliers_with_missing_values():
    dataframe = pd.DataFrame({
        "salary": [10, 12, None, 14, 15, 16, 100],
    })

    cleaned, report = treat_outliers(
        dataframe,
        ["salary"],
        strategy=OutlierTreatmentStrategy.CAP,
    )

    assert pd.isna(cleaned["salary"].iloc[2])
    assert cleaned["salary"].max() < 100
    assert report["total_outlier_cells_treated"] == 1


def test_treat_outliers_with_invalid_strategy():
    dataframe = pd.DataFrame({"salary": [10, 20, 30]})

    with pytest.raises(
        ValueError,
        match="Unsupported outlier treatment strategy",
    ):
        treat_outliers(dataframe, ["salary"], strategy="invalid")


def test_treat_outliers_preserves_original_dataframe():
    dataframe = pd.DataFrame({
        "salary": [10, 12, 13, 14, 15, 16, 100],
    })

    original = dataframe.copy(deep=True)

    treat_outliers(
        dataframe,
        ["salary"],
        strategy=OutlierTreatmentStrategy.CAP,
    )

    pd.testing.assert_frame_equal(dataframe, original)


def test_treat_outliers_with_all_missing_column():
    dataframe = pd.DataFrame({
        "salary": [None, None, None],
    })

    cleaned, report = treat_outliers(
        dataframe,
        ["salary"],
        strategy=OutlierTreatmentStrategy.CAP,
    )

    pd.testing.assert_frame_equal(cleaned, dataframe)
    assert report["total_outlier_cells_detected"] == 0
    assert report["total_outlier_cells_treated"] == 0


def test_treat_outliers_with_no_outliers():
    dataframe = pd.DataFrame({
        "salary": [10, 11, 12, 13, 14],
    })

    cleaned, report = treat_outliers(
        dataframe,
        ["salary"],
        strategy=OutlierTreatmentStrategy.DROP,
    )

    assert len(cleaned) == 5
    assert report["rows_removed"] == 0


def test_convert_text_to_numeric():
    dataframe = pd.DataFrame({"salary": ["100", "200", "300"]})

    result, report = convert_data_types(
        dataframe,
        {"salary": DataTypeTarget.NUMERIC},
    )

    assert result["salary"].tolist() == [100, 200, 300]
    assert pd.api.types.is_numeric_dtype(result["salary"])
    assert report["columns_converted"] == 1
    assert report["total_values_converted"] == 3


def test_convert_text_to_integer():
    dataframe = pd.DataFrame({"age": ["20", "25", "30"]})

    result, report = convert_data_types(
        dataframe,
        {"age": "integer"},
    )

    assert result["age"].tolist() == [20, 25, 30]
    assert str(result["age"].dtype) == "Int64"
    assert report["columns"]["age"]["converted_values"] == 3


def test_convert_integer_with_missing_values():
    dataframe = pd.DataFrame({"age": ["20", None, "30"]})

    result, report = convert_data_types(
        dataframe,
        {"age": "integer"},
    )

    assert result["age"].iloc[0] == 20
    assert pd.isna(result["age"].iloc[1])
    assert result["age"].iloc[2] == 30
    assert report["columns"]["age"]["missing_values"] == 1


def test_convert_numeric_with_missing_values():
    dataframe = pd.DataFrame({"salary": ["100", None, "300"]})

    result, report = convert_data_types(
        dataframe,
        {"salary": "numeric"},
    )

    assert result["salary"].iloc[0] == 100
    assert pd.isna(result["salary"].iloc[1])
    assert result["salary"].iloc[2] == 300
    assert report["total_missing_values"] == 1


def test_reject_invalid_numeric_values():
    dataframe = pd.DataFrame({"salary": ["100", "invalid", "300"]})

    with pytest.raises(ValueError, match="cannot be converted"):
        convert_data_types(dataframe, {"salary": "numeric"})


def test_reject_invalid_integer_values():
    dataframe = pd.DataFrame({"age": ["20", "25.5", "30"]})

    with pytest.raises(ValueError, match="invalid integer"):
        convert_data_types(dataframe, {"age": "integer"})


def test_reject_non_numeric_integer_values():
    dataframe = pd.DataFrame({"age": ["20", "unknown", "30"]})

    with pytest.raises(ValueError, match="invalid integer"):
        convert_data_types(dataframe, {"age": "integer"})


def test_convert_column_to_string():
    dataframe = pd.DataFrame({"employee_id": [101, 102, 103]})

    result, report = convert_data_types(
        dataframe,
        {"employee_id": "string"},
    )

    assert result["employee_id"].tolist() == ["101", "102", "103"]
    assert str(result["employee_id"].dtype) == "string"
    assert report["columns"]["employee_id"]["converted_values"] == 3


def test_convert_column_to_datetime():
    dataframe = pd.DataFrame({
        "joining_date": ["2024-01-10", "2024-02-15"]
    })

    result, report = convert_data_types(
        dataframe,
        {"joining_date": "datetime"},
    )

    assert pd.api.types.is_datetime64_any_dtype(
        result["joining_date"]
    )
    assert report["columns_converted"] == 1


def test_reject_invalid_datetime_values():
    dataframe = pd.DataFrame({
        "joining_date": ["2024-01-10", "not-a-date"]
    })

    with pytest.raises(ValueError, match="cannot be converted"):
        convert_data_types(dataframe, {"joining_date": "datetime"})


def test_datetime_conversion_preserves_missing_values():
    dataframe = pd.DataFrame({
        "joining_date": ["2024-01-10", None]
    })

    result, report = convert_data_types(
        dataframe,
        {"joining_date": "datetime"},
    )

    assert pd.notna(result["joining_date"].iloc[0])
    assert pd.isna(result["joining_date"].iloc[1])
    assert report["columns"]["joining_date"]["missing_values"] == 1


def test_convert_multiple_columns():
    dataframe = pd.DataFrame({
        "age": ["20", "30"],
        "salary": ["1000.5", "2000.5"],
        "name": [101, 102],
    })

    result, report = convert_data_types(
        dataframe,
        {
            "age": "integer",
            "salary": "numeric",
            "name": "string",
        },
    )

    assert result["age"].tolist() == [20, 30]
    assert result["salary"].tolist() == [1000.5, 2000.5]
    assert result["name"].tolist() == ["101", "102"]
    assert report["columns_converted"] == 3
    assert report["total_values_converted"] == 6


def test_original_dataframe_is_not_modified():
    dataframe = pd.DataFrame({"age": ["20", "30"]})
    original = dataframe.copy(deep=True)

    convert_data_types(dataframe, {"age": "integer"})

    pd.testing.assert_frame_equal(dataframe, original)


def test_reject_unknown_column():
    dataframe = pd.DataFrame({"age": ["20", "30"]})

    with pytest.raises(ValueError, match="Unknown columns"):
        convert_data_types(dataframe, {"salary": "numeric"})


def test_reject_unsupported_target():
    dataframe = pd.DataFrame({"age": ["20", "30"]})

    with pytest.raises(ValueError, match="Unsupported conversion target"):
        convert_data_types(dataframe, {"age": "boolean"})


def test_reject_duplicate_column_names():
    dataframe = pd.DataFrame(
        [["20", "30"]],
        columns=["age", "age"],
    )

    with pytest.raises(ValueError, match="Duplicate column names"):
        convert_data_types(dataframe, {"age": "integer"})


def test_empty_conversion_configuration():
    dataframe = pd.DataFrame({"age": ["20", "30"]})

    result, report = convert_data_types(dataframe, {})

    pd.testing.assert_frame_equal(result, dataframe)
    assert report["columns_converted"] == 0
    assert report["total_values_converted"] == 0


def test_convert_empty_integer_column():
    dataframe = pd.DataFrame({
        "age": pd.Series(dtype="object"),
    })

    result, report = convert_data_types(
        dataframe,
        {"age": "integer"},
    )

    assert str(result["age"].dtype) == "Int64"
    assert report["columns"]["age"]["converted_values"] == 0


def test_convert_all_missing_integer_column():
    dataframe = pd.DataFrame({"age": [None, None, None]})

    result, report = convert_data_types(
        dataframe,
        {"age": "integer"},
    )

    assert result["age"].isna().all()
    assert str(result["age"].dtype) == "Int64"
    assert report["columns"]["age"]["missing_values"] == 3


def test_reject_non_dataframe_input():
    with pytest.raises(TypeError, match="Pandas DataFrame"):
        convert_data_types([1, 2, 3], {"age": "integer"})


def test_reject_non_dictionary_configuration():
    dataframe = pd.DataFrame({"age": ["20", "30"]})

    with pytest.raises(TypeError, match="dictionary"):
        convert_data_types(dataframe, ["age"])