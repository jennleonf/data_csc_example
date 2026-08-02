# src/data_cdc/config.py
from dataclasses import dataclass
import os

@dataclass(frozen=True)
class PipelineConfig:
    input_path: str = os.getenv("INPUT_DATA_PATH", "data/users")
    db_path: str = os.getenv("DUCKDB_PATH", "data/analytics.duckdb")
    target_table: str = os.getenv("DUCKDB_TABLE", "dim_users")

config = PipelineConfig()