
from pathlib import Path

from backend.app.models.enums import DatasetFormat
from backend.app.services.data_processing.loader import load_dataset
from backend.app.services.data_processing.profiler import profile_dataset
from backend.app.services.data_processing.quality import assess_data_quality


def process_dataset(
    file_path: Path,
    file_format: DatasetFormat,
) -> dict:
    """Load a dataset and generate its profile and quality assessment."""

    dataframe = load_dataset(file_path, file_format)

    profile = profile_dataset(dataframe)
    quality = assess_data_quality(dataframe)

    return {
        "profile": profile,
        "quality": quality,
    }