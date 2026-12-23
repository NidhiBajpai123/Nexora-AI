
import pandas as pd

from backend.app.models.enums import DatasetFormat
from backend.app.services.data_processing.processing_service import (
    process_dataset,
)


def test_process_csv_dataset(tmp_path):
    file_path = tmp_path / "sales.csv"
    file_path.write_text(
        "product,sales\nLaptop,50000\nMobile,30000"
    )

    result = process_dataset(file_path, DatasetFormat.CSV)

    assert "profile" in result
    assert "quality" in result
    assert result["profile"]["total_rows"] == 2
    assert result["profile"]["total_columns"] == 2
    assert result["quality"]["quality_score"] == 100.0


def test_process_dataset_with_missing_values(tmp_path):
    file_path = tmp_path / "employees.csv"
    file_path.write_text(
        "name,salary\nAlice,50000\nBob,\nCharlie,60000"
    )

    result = process_dataset(file_path, DatasetFormat.CSV)

    assert result["profile"]["total_rows"] == 3
    assert result["profile"]["columns"][1]["missing_values"] == 1
    assert result["quality"]["missing_cells"] == 1


def test_process_xlsx_dataset(tmp_path):
    file_path = tmp_path / "sales.xlsx"

    dataframe = pd.DataFrame({
        "product": ["Laptop", "Mobile"],
        "sales": [50000, 30000],
    })

    dataframe.to_excel(file_path, index=False)

    result = process_dataset(file_path, DatasetFormat.XLSX)

    assert result["profile"]["total_rows"] == 2
    assert result["profile"]["total_columns"] == 2
    assert result["quality"]["quality_score"] == 100.0