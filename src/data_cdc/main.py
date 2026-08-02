from pathlib import Path

from data_cdc.extractor import read_jsonl
from data_cdc.transformer import build_clean_layer, transform_and_anonymize_event
from data_cdc.utils import parse_args


def run_pipeline():
    args = parse_args()

    input_path = Path(args.input_path)
    db_path = args.db_path
    table_name = args.table_name

    print("--- Starting CDC Ingestion Pipeline ---")
    print(f"Reading from:  {input_path.resolve()}")
    print(f"Target DB:     {db_path}")
    print(f"Target Table:  {table_name}")

    if not input_path.exists():
        print(f"Error: Input path '{input_path}' does not exist.")
        return

    # 1. Extract raw events
    raw_events = read_jsonl(input_path)

    # 2. Transform & Anonymize
    anonymized_events = [
        transformed
        for raw_e in raw_events
        if (transformed := transform_and_anonymize_event(raw_e)) is not None
    ]

    print(f"Successfully processed {len(anonymized_events)} CDC events.")

    # 3. Load into DuckDB Clean Layer
    if anonymized_events:
        build_clean_layer(
            events=anonymized_events, db_path=db_path, table_name=table_name
        )
        print("--- Pipeline execution completed successfully! ---")
    else:
        print("No valid events found to ingest.")


if __name__ == "__main__":
    run_pipeline()