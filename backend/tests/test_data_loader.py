
import pandas as pd
import pytest

from backend.app.models.enums import DatasetFormat
from backend.app.services.data_processing.loader import load_dataset


def test_load_csv_file(tmp_path):
    file_path = tmp_path / "sample.csv"
    file_path.write_text("name,age\nAlice,25\nBob,30")

    dataframe = load_dataset(file_path, DatasetFormat.CSV)

    assert len(dataframe) == 2
    assert list(dataframe.columns) == ["name", "age"]


def test_load_xlsx_file(tmp_path):
    file_path = tmp_path / "sample.xlsx"

    dataframe = pd.DataFrame({
        "name": ["Alice", "Bob"],
        "age": [25, 30],
    })

    dataframe.to_excel(file_path, index=False)

    result = load_dataset(file_path, DatasetFormat.XLSX)

    assert len(result) == 2
    assert list(result.columns) == ["name", "age"]


def test_load_xls_file(tmp_path, monkeypatch):
    file_path = tmp_path / "sample.xls"
    file_path.write_bytes(b"test")

    expected = pd.DataFrame({
        "name": ["Alice", "Bob"],
        "age": [25, 30],
    })

    def mock_read_excel(path, engine):
        assert path == file_path
        assert engine == "xlrd"
        return expected

    monkeypatch.setattr(pd, "read_excel", mock_read_excel)

    result = load_dataset(file_path, DatasetFormat.XLS)

    assert len(result) == 2
    assert list(result.columns) == ["name", "age"]


def test_missing_file_raises_error(tmp_path):
    file_path = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        load_dataset(file_path, DatasetFormat.CSV)


def test_empty_csv_raises_error(tmp_path):
    file_path = tmp_path / "empty.csv"
    file_path.write_text("")

    with pytest.raises(ValueError):
        load_dataset(file_path, DatasetFormat.CSV)