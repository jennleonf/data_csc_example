import hashlib
from datetime import datetime, timezone, UTC
from typing import Any
import duckdb
import pyarrow as pa


def calculate_age_group(dob_str: str | None) -> str | None:
    """Converts YYYY-MM-DD birthdate into a 10-year age group (e.g., [40-50])."""
    if not dob_str:
        return None

    try:
        dob = datetime.strptime(dob_str, "%Y-%m-%d")
        today = datetime.now(timezone.utc)
        age = (
            today.year
            - dob.year
            - ((today.month, today.day) < (dob.month, dob.day))
        )

        lower_bound = (age // 10) * 10
        upper_bound = lower_bound + 10
        return f"[{lower_bound}-{upper_bound}]"
    except ValueError:
        return None


def transform_and_anonymize_event(event: dict[str, Any]) -> dict[str, Any] | None:
    """Parses MongoDB change stream records and scrubs PII."""
    metadata = event.get("source_metadata", {})
    payload = event.get("payload", {})

    raw_id = payload.get("_id")
    if not raw_id:
        return None

    user_id_hash = hashlib.sha256(str(raw_id).encode("utf-8")).hexdigest()[:12]
    op_type = metadata.get("change_type", "INSERT")

    gender = payload.get("gender") if op_type != "DELETE" else None
    email = payload.get("email", "") or ""
    age_group = calculate_age_group(payload.get("birthday")) if op_type != "DELETE" else None

    address = payload.get("address") if isinstance(payload.get("address"), dict) else {}
    country = address.get("country") if op_type != "DELETE" else None
    
    return {
        "event_uuid": event.get("uuid"),
        "user_id_hash": user_id_hash,
        "op_type": op_type,
        "source_timestamp": event.get("source_timestamp"),
        "read_timestamp": event.get("read_timestamp"),
        "is_gmail": email.lower().endswith("@gmail.com") if op_type != "DELETE" else False,
        "gender": gender,
        "age_group": age_group,
        "country": country,
        "transformed_at": datetime.now(UTC).isoformat(),
    }

def build_clean_layer(
    events: list[dict[str, Any]], db_path: str, table_name: str = "dim_users"
) -> None:
    """Ingests anonymized CDC events into DuckDB using PyArrow and builds current state."""
    if not events:
        print("No events to process.")
        return

    arrow_table = pa.Table.from_pylist(events)
    con = duckdb.connect(database=db_path)

    # 1. Persist ALL events permanently to disk as stg_events (No TEMP keyword!)
    con.execute("CREATE OR REPLACE TABLE stg_events AS SELECT * FROM arrow_table")

    # 2. Build the current active snapshot table (dim_users)
    clean_query = f"""
    CREATE OR REPLACE TABLE {table_name} AS
    WITH ranked_events AS (
        SELECT 
            *,
            ROW_NUMBER() OVER (
                PARTITION BY user_id_hash 
                ORDER BY source_timestamp DESC, read_timestamp DESC
            ) as rn
        FROM stg_events
    )
    SELECT 
        user_id_hash,
        gender,
        age_group,
        is_gmail,
        country,
        source_timestamp as last_updated_at,
        transformed_at
    FROM ranked_events
    WHERE rn = 1 AND op_type != 'DELETE';
    """

    con.execute(clean_query)
    print(f"Clean layer '{table_name}' and 'stg_events' built successfully in DuckDB.")
    con.close()