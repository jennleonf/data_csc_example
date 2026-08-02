import json
from pathlib import Path
from typing import Generator


def read_jsonl(path: str | Path) -> Generator[dict, None, None]:
    """Recursively reads all .jsonl files in the partitioned folder structure."""
    target_path = Path(path)

    if not target_path.exists():
        raise FileNotFoundError(f"Input path does not exist: {target_path}")

    if target_path.is_file():
        files_to_read = [target_path]
    else:
        files_to_read = [
            p for p in target_path.rglob("*.jsonl")
            if p.is_file() and not p.name.startswith(".")
        ]

    for file_path in files_to_read:
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    yield json.loads(line)