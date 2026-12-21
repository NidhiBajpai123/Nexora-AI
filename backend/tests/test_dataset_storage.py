
import pytest

from backend.app.services import dataset_storage


def test_create_dataset_storage_file(tmp_path, monkeypatch):
    monkeypatch.setattr(
        dataset_storage.settings,
        "dataset_storage_dir",
        str(tmp_path),
    )

    storage_key, file_path = (
        dataset_storage.create_dataset_storage_file("csv")
    )

    assert file_path.exists()
    assert file_path.is_file()
    assert file_path.name == storage_key
    assert storage_key.endswith(".csv")
    assert file_path.read_bytes() == b""


def test_storage_key_is_unique(tmp_path, monkeypatch):
    monkeypatch.setattr(
        dataset_storage.settings,
        "dataset_storage_dir",
        str(tmp_path),
    )

    first_key, _ = dataset_storage.create_dataset_storage_file("csv")
    second_key, _ = dataset_storage.create_dataset_storage_file("csv")

    assert first_key != second_key


def test_delete_dataset_file(tmp_path, monkeypatch):
    monkeypatch.setattr(
        dataset_storage.settings,
        "dataset_storage_dir",
        str(tmp_path),
    )

    storage_key, file_path = (
        dataset_storage.create_dataset_storage_file("csv")
    )

    file_path.write_bytes(b"test data")

    dataset_storage.delete_dataset_file(storage_key)

    assert not file_path.exists()


def test_delete_rejects_path_traversal(tmp_path, monkeypatch):
    monkeypatch.setattr(
        dataset_storage.settings,
        "dataset_storage_dir",
        str(tmp_path),
    )

    with pytest.raises(ValueError, match="Invalid dataset storage key"):
        dataset_storage.delete_dataset_file("../outside.csv")


def test_create_rejects_invalid_extension(tmp_path, monkeypatch):
    monkeypatch.setattr(
        dataset_storage.settings,
        "dataset_storage_dir",
        str(tmp_path),
    )

    with pytest.raises(ValueError, match="Invalid dataset file extension"):
        dataset_storage.create_dataset_storage_file("../csv")