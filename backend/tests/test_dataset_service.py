
from pathlib import Path
from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from backend.app.models.dataset import Dataset
from backend.app.models.enums import DatasetFormat
from backend.app.services import dataset_service


def test_create_dataset(tmp_path, monkeypatch):
    mock_db = MagicMock()
    project_id = uuid4()
    file_path = tmp_path / "test-storage-key.csv"

    monkeypatch.setattr(
        dataset_service,
        "delete_dataset_file",
        MagicMock(),
    )

    monkeypatch.setattr(
        dataset_service,
        "create_dataset_storage_file",
        lambda extension: ("test-storage-key.csv", file_path),
    ) if hasattr(dataset_service, "create_dataset_storage_file") else None

    result = dataset_service.create_dataset(
        db=mock_db,
        project_id=project_id,
        name="Sales Data",
        original_filename="sales.csv",
        file_format=DatasetFormat.CSV,
        file_path=file_path,
        file_size_bytes=18,
    )

    created_dataset = mock_db.add.call_args.args[0]

    assert isinstance(created_dataset, Dataset)
    assert created_dataset.project_id == project_id
    assert created_dataset.name == "Sales Data"
    assert created_dataset.original_filename == "sales.csv"
    assert created_dataset.file_format == DatasetFormat.CSV
    assert created_dataset.file_size_bytes == 18
    assert created_dataset.storage_key == "test-storage-key.csv"

    mock_db.commit.assert_called_once()
    mock_db.refresh.assert_called_once_with(created_dataset)
    assert result is created_dataset


def test_create_dataset_rolls_back_and_deletes_file_on_failure(
    tmp_path,
    monkeypatch,
):
    mock_db = MagicMock()
    project_id = uuid4()
    file_path = tmp_path / "test-storage-key.csv"
    delete_mock = MagicMock()

    monkeypatch.setattr(
        dataset_service,
        "delete_dataset_file",
        delete_mock,
    )

    mock_db.commit.side_effect = Exception("Database error")

    with pytest.raises(Exception, match="Database error"):
        dataset_service.create_dataset(
            db=mock_db,
            project_id=project_id,
            name="Sales Data",
            original_filename="sales.csv",
            file_format=DatasetFormat.CSV,
            file_path=file_path,
            file_size_bytes=10,
        )

    mock_db.rollback.assert_called_once()
    delete_mock.assert_called_once_with("test-storage-key.csv")


def test_get_project_datasets():
    mock_db = MagicMock()
    project_id = uuid4()

    expected_datasets = [
        MagicMock(spec=Dataset),
        MagicMock(spec=Dataset),
    ]

    mock_query = mock_db.query.return_value
    mock_query.filter.return_value.order_by.return_value.all.return_value = (
        expected_datasets
    )

    result = dataset_service.get_project_datasets(
        db=mock_db,
        project_id=project_id,
    )

    mock_db.query.assert_called_once_with(Dataset)

    filter_condition = mock_query.filter.call_args.args[0]

    assert filter_condition.left.name == "project_id"
    assert filter_condition.right.value == project_id
    assert result == expected_datasets


def test_get_dataset_by_id():
    mock_db = MagicMock()
    project_id = uuid4()
    dataset_id = uuid4()

    expected_dataset = MagicMock(spec=Dataset)

    mock_query = mock_db.query.return_value
    mock_query.filter.return_value.first.return_value = expected_dataset

    result = dataset_service.get_dataset_by_id(
        db=mock_db,
        project_id=project_id,
        dataset_id=dataset_id,
    )

    mock_db.query.assert_called_once_with(Dataset)

    filter_conditions = mock_query.filter.call_args.args

    assert len(filter_conditions) == 2

    filtered_columns = {
        condition.left.name: condition.right.value
        for condition in filter_conditions
    }

    assert filtered_columns["id"] == dataset_id
    assert filtered_columns["project_id"] == project_id
    assert result is expected_dataset


def test_get_dataset_by_id_returns_none_when_not_found():
    mock_db = MagicMock()
    project_id = uuid4()
    dataset_id = uuid4()

    mock_query = mock_db.query.return_value
    mock_query.filter.return_value.first.return_value = None

    result = dataset_service.get_dataset_by_id(
        db=mock_db,
        project_id=project_id,
        dataset_id=dataset_id,
    )

    assert result is None
    mock_query.filter.assert_called_once()