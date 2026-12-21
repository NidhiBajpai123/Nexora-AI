
import csv
from pathlib import Path

import xlrd
from openpyxl import load_workbook

from backend.app.core.config import settings
from backend.app.models.enums import DatasetFormat


def validate_dataset_file(
    filename: str,
    file_size_bytes: int,
    file_header: bytes | None = None,
    file_path: Path | None = None,
) -> DatasetFormat:
    """Validate dataset filename, size, signature, and file structure."""

    if not filename or not filename.strip():
        raise ValueError("Filename cannot be empty.")

    if file_size_bytes <= 0:
        raise ValueError("Uploaded file cannot be empty.")

    max_size_bytes = settings.max_dataset_size_mb * 1024 * 1024

    if file_size_bytes > max_size_bytes:
        raise ValueError(
            f"File exceeds the maximum allowed size of "
            f"{settings.max_dataset_size_mb} MB."
        )

    extension = Path(filename).suffix.lower().lstrip(".")

    if extension not in settings.allowed_dataset_extensions:
        raise ValueError(
            "Unsupported file format. Allowed formats: "
            + ", ".join(settings.allowed_dataset_extensions)
        )

    file_format = DatasetFormat(extension)

    if file_header is not None:
        if file_format == DatasetFormat.XLSX:
            if not file_header.startswith(b"PK"):
                raise ValueError("Invalid XLSX file content.")

        elif file_format == DatasetFormat.XLS:
            expected_signature = bytes.fromhex("D0CF11E0A1B11AE1")

            if not file_header.startswith(expected_signature):
                raise ValueError("Invalid XLS file content.")

        elif file_format == DatasetFormat.CSV:
            try:
                file_header.decode("utf-8-sig")
            except UnicodeDecodeError as exc:
                raise ValueError("Invalid CSV file encoding.") from exc

    if file_path is not None:
        if file_format == DatasetFormat.CSV:
            try:
                with file_path.open(
                    "r",
                    encoding="utf-8-sig",
                    newline="",
                ) as csv_file:
                    reader = csv.reader(csv_file)
                    rows = list(reader)

                if not rows or not rows[0]:
                    raise ValueError("CSV file contains no tabular data.")

                column_count = len(rows[0])

                if any(len(row) != column_count for row in rows):
                    raise ValueError("CSV file contains inconsistent columns.")

            except UnicodeDecodeError as exc:
                raise ValueError("Invalid CSV file encoding.") from exc

            except csv.Error as exc:
                raise ValueError("Invalid CSV file structure.") from exc

        elif file_format == DatasetFormat.XLSX:
            try:
                workbook = load_workbook(
                    filename=file_path,
                    read_only=True,
                    data_only=True,
                )

                try:
                    if not workbook.sheetnames:
                        raise ValueError(
                            "XLSX workbook contains no worksheets."
                        )
                finally:
                    workbook.close()

            except Exception as exc:
                raise ValueError(
                    "Invalid XLSX workbook structure."
                ) from exc

        elif file_format == DatasetFormat.XLS:
            try:
                workbook = xlrd.open_workbook(
                    filename=str(file_path),
                    on_demand=True,
                )

                try:
                    if workbook.nsheets == 0:
                        raise ValueError(
                            "XLS workbook contains no worksheets."
                        )
                finally:
                    workbook.release_resources()

            except Exception as exc:
                raise ValueError(
                    "Invalid XLS workbook structure."
                ) from exc

    return file_format