import os
from unittest.mock import patch
from data_cdc.utils import parse_args


def test_parse_args_defaults():
    with patch("sys.argv", ["main.py"]):
        args = parse_args()
        assert args.input_path == "data/users"
        assert args.db_path == "data/analytics.duckdb"
        assert args.table_name == "dim_users"


def test_parse_args_custom_env_vars():
    env_vars = {
        "INPUT_DATA_PATH": "custom/path",
        "DUCKDB_PATH": "custom/db.duckdb",
        "DUCKDB_TABLE": "custom_users",
    }
    with patch.dict(os.environ, env_vars), patch("sys.argv", ["main.py"]):
        args = parse_args()
        assert args.input_path == "custom/path"
        assert args.db_path == "custom/db.duckdb"
        assert args.table_name == "custom_users"