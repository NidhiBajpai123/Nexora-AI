from pathlib import Path

import pandas as pd

from backend.app.models.enums import DatasetFormat


def load_dataset(
    file_path: Path,
    file_format: DatasetFormat,
) -> pd.DataFrame:
    """Load a supported dataset file into a Pandas DataFrame."""

    if not file_path.is_file():
        raise FileNotFoundError("Dataset file not found.")

    try:
        if file_format == DatasetFormat.CSV:
            dataframe = pd.read_csv(file_path)

        elif file_format == DatasetFormat.XLSX:
            dataframe = pd.read_excel(file_path, engine="openpyxl")

        elif file_format == DatasetFormat.XLS:
            dataframe = pd.read_excel(file_path, engine="xlrd")

        else:
            raise ValueError("Unsupported dataset format.")

    except (pd.errors.EmptyDataError, pd.errors.ParserError) as exc:
        raise ValueError("Unable to read dataset file.") from exc

    if dataframe.empty and len(dataframe.columns) == 0:
        raise ValueError("Dataset contains no tabular data.")

    return dataframe