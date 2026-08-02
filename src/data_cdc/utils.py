import argparse
import os


def parse_args() -> argparse.Namespace:
    """Parse CLI arguments with fallbacks to env variables or local defaults."""
    parser = argparse.ArgumentParser(
        description="CDC Anonymization & Ingestion Pipeline for DuckDB"
    )

    parser.add_argument(
        "--input-path",
        type=str,
        default=os.getenv("INPUT_DATA_PATH", "data/users"),
        help="Path to input JSONL file or directory tree (default: data/users)",
    )
    parser.add_argument(
        "--db-path",
        type=str,
        default=os.getenv("DUCKDB_PATH", "data/analytics.duckdb"),
        help="Path to output DuckDB database file (default: data/analytics.duckdb)",
    )
    parser.add_argument(
        "--table-name",
        type=str,
        default=os.getenv("DUCKDB_TABLE", "dim_users"),
        help="Target table name in DuckDB (default: dim_users)",
    )

    return parser.parse_args()