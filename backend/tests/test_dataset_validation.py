
import pytest
from openpyxl import Workbook

from backend.app.models.enums import DatasetFormat
from backend.app.services.dataset_validation import validate_dataset_file
from unittest.mock import MagicMock, patch


def test_valid_csv_extension():
    assert validate_dataset_file("sales.csv", 100) == DatasetFormat.CSV


def test_valid_xlsx_extension():
    assert validate_dataset_file("sales.xlsx", 100) == DatasetFormat.XLSX


def test_valid_xls_extension():
    assert validate_dataset_file("sales.xls", 100) == DatasetFormat.XLS


def test_extension_is_case_insensitive():
    assert validate_dataset_file("sales.CSV", 100) == DatasetFormat.CSV


def test_empty_filename():
    with pytest.raises(ValueError, match="Filename cannot be empty"):
        validate_dataset_file("", 100)


def test_empty_file():
    with pytest.raises(ValueError, match="cannot be empty"):
        validate_dataset_file("sales.csv", 0)


def test_unsupported_extension():
    with pytest.raises(ValueError, match="Unsupported file format"):
        validate_dataset_file("sales.txt", 100)


def test_file_size_exceeds_limit():
    with pytest.raises(ValueError, match="maximum allowed size"):
        validate_dataset_file("sales.csv", 51 * 1024 * 1024)


def test_file_size_at_limit():
    assert validate_dataset_file(
        "sales.csv", 50 * 1024 * 1024
    ) == DatasetFormat.CSV


def test_invalid_xlsx_signature():
    with pytest.raises(ValueError, match="Invalid XLSX"):
        validate_dataset_file("sales.xlsx", 100, b"NOT A ZIP")


def test_valid_xlsx_signature():
    assert validate_dataset_file(
        "sales.xlsx", 100, b"PK\x03\x04data"
    ) == DatasetFormat.XLSX


def test_invalid_xls_signature():
    with pytest.raises(ValueError, match="Invalid XLS"):
        validate_dataset_file("sales.xls", 100, b"NOT AN XLS")


def test_valid_xls_signature():
    signature = bytes.fromhex("D0CF11E0A1B11AE1")
    assert validate_dataset_file(
        "sales.xls", 100, signature
    ) == DatasetFormat.XLS


def test_invalid_csv_encoding():
    with pytest.raises(ValueError, match="Invalid CSV"):
        validate_dataset_file("sales.csv", 100, b"\xff\xfe\xfa")


def test_valid_csv_encoding():
    assert validate_dataset_file(
        "sales.csv", 100, b"name,sales\nA,100"
    ) == DatasetFormat.CSV


def test_valid_csv_structure(tmp_path):
    file_path = tmp_path / "sales.csv"
    file_path.write_text(
        "name,sales\nAlice,100\nBob,200\n",
        encoding="utf-8",
    )

    result = validate_dataset_file(
        "sales.csv",
        file_path.stat().st_size,
        b"name,sale",
        file_path,
    )

    assert result == DatasetFormat.CSV


def test_invalid_csv_structure(tmp_path):
    file_path = tmp_path / "sales.csv"
    file_path.write_text(
        "name,sales\nAlice,100,extra\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="inconsistent columns"):
        validate_dataset_file(
            "sales.csv",
            file_path.stat().st_size,
            b"name,sale",
            file_path,
        )


def test_valid_xlsx_workbook(tmp_path):
    file_path = tmp_path / "sales.xlsx"

    workbook = Workbook()
    worksheet = workbook.active
    worksheet.append(["Name", "Sales"])
    worksheet.append(["Alice", 100])
    workbook.save(file_path)
    workbook.close()

    with file_path.open("rb") as file:
        header = file.read(8)

    result = validate_dataset_file(
        "sales.xlsx",
        file_path.stat().st_size,
        header,
        file_path,
    )

    assert result == DatasetFormat.XLSX


def test_invalid_xlsx_workbook(tmp_path):
    file_path = tmp_path / "sales.xlsx"
    file_path.write_bytes(b"PK\x03\x04not a real workbook")

    with pytest.raises(ValueError, match="Invalid XLSX workbook"):
        validate_dataset_file(
            "sales.xlsx",
            file_path.stat().st_size,
            b"PK\x03\x04not",
            file_path,
        )

def test_valid_xls_workbook(tmp_path):
    file_path = tmp_path / "sales.xls"
    file_path.write_bytes(bytes.fromhex("D0CF11E0A1B11AE1"))

    mock_workbook = MagicMock()
    mock_workbook.nsheets = 1

    with patch(
        "backend.app.services.dataset_validation.xlrd.open_workbook",
        return_value=mock_workbook,
    ):
        result = validate_dataset_file(
            "sales.xls",
            file_path.stat().st_size,
            file_path.read_bytes(),
            file_path,
        )

    assert result == DatasetFormat.XLS
    mock_workbook.release_resources.assert_called_once()


def test_invalid_xls_workbook(tmp_path):
    file_path = tmp_path / "sales.xls"
    file_path.write_bytes(bytes.fromhex("D0CF11E0A1B11AE1"))

    with patch(
        "backend.app.services.dataset_validation.xlrd.open_workbook",
        side_effect=Exception("Invalid workbook"),
    ):
        with pytest.raises(
            ValueError,
            match="Invalid XLS workbook structure",
        ):
            validate_dataset_file(
                "sales.xls",
                file_path.stat().st_size,
                file_path.read_bytes(),
                file_path,
            )