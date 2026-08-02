import pytest
from data_cdc.extractor import read_jsonl


def test_read_jsonl_single_file(tmp_path):
    # Create a temporary JSONL file
    file_path = tmp_path / "test_events.jsonl"
    file_path.write_text('{"id": 1}\n\n{"id": 2}\n', encoding="utf-8")

    records = list(read_jsonl(file_path))

    assert len(records) == 2
    assert records[0]["id"] == 1
    assert records[1]["id"] == 2


def test_read_jsonl_nested_directories(tmp_path):
    # Simulate partition folders: data/users/2026/02/05/16/events.jsonl
    partition_dir = tmp_path / "2026" / "02" / "05" / "16"
    partition_dir.mkdir(parents=True)

    file_1 = partition_dir / "events-01.jsonl"
    file_1.write_text('{"event": "a"}\n', encoding="utf-8")

    file_2 = partition_dir / "events-02.jsonl"
    file_2.write_text('{"event": "b"}\n', encoding="utf-8")

    # Crawl from the root temporary directory
    records = list(read_jsonl(tmp_path))

    assert len(records) == 2
    events = [r["event"] for r in records]
    assert "a" in events and "b" in events


def test_read_jsonl_nonexistent_path():
    with pytest.raises(FileNotFoundError):
        list(read_jsonl("non_existent_folder_path"))