# Data CDC Anonymization Pipeline

A modern, pythonic Change Data Capture (CDC) processing pipeline built with **Python 3.12**, **DuckDB**, **Poetry**, and **Ruff**. 

This pipeline reads MongoDB change stream JSONL files, anonymizes PII (hashing IDs, bucketing dates of birth into 10-year age groups, stripping direct PII), and constructs an active user state layer using DuckDB's native windowing features.

## 🛠 Project Architecture

```text
data_cdc_example/
├── .github/
│   └── workflows/
│       └── pr-checks.yml            # CI check: runs pytest on every PR
├── data/                       # Local data folder (git-ignored)
│   └── users/                  # Put your raw partitioned JSONL events here!
├── tests/                      # Pytest suite
│   ├── unit/
│   │   ├── test_extractor.py
│   │   └── test_transformer.py
│   └── integration/
│       └── test_pipeline.py
├── src/
│   └── data_cdc/               # Main package directory
│       ├── __init__.py
│       ├── __main__.py         # Package entrypoint (python -m data_cdc)
│       ├── extractor.py        # Partitioned JSONL file crawler
│       ├── transformer.py      # PII scrubbing & DuckDB CDC layer builder
│       ├── utils.py            # CLI argument parser with env fallbacks
│       └── main.py             # Pipeline orchestrator
├── Dockerfile                  # Production multi-stage Docker build
├── pyproject.toml              # Dependencies & tool configurations
└── README.md
```
----

## 🚀 Getting Started

Prerequisites
- Python 3.12.9
- Poetry

### 1. Installation
Clone the repository and install dependencies using Poetry:
```
git clone https://github.com/jennleonf/data_cdc_example.git
cd data_cdc_example
poetry env use 3.12.9
poetry install
```

### 2. Prepare Data Directory

Before running the pipeline locally, create the local data/ directory and place your partitioned users/ folder inside it:
- Create local data folder structure
- Copy your partition folders (e.g. 2026/02/05/16/events-*.jsonl) into data/users/
```Bash
mkdir -p data/users
```
---

## 💻 Running the Pipeline Locally

### 1. Default Execution
Run using default local paths (`data/users` for input, `data/analytics.duckdb` for output):

```Bash
poetry run python -m data_cdc
```

### 2. Custom Execution via CLI Arguments
Pass explicit input directories or custom database files:

```Bash
poetry run python -m data_cdc \
  --input-path data/users/2026/02/05 \
  --db-path data/custom_analytics.duckdb \
  --table-name dim_users
```
### 3. Execution via Environment Variables

```Bash
INPUT_DATA_PATH="data/users/2026/02/05/16" DUCKDB_PATH="data/analytics.duckdb" poetry run python -m data_cdc
```

## 🧪 Testing Guide
We use pytest for unit and integration testing. Add pytest to dev dependencies if you haven't yet:


Run all tests:

```Bash
# Run tests
poetry run pytest

# Run linter
poetry run ruff check .
```


## 🧪 Generating Test Data & Expected Payload Structure

If you want to create your own synthetic datasets to test or benchmark this ingestion pipeline, the pipeline expects **JSONL (JSON Lines)** files formatted according to standard **MongoDB Change Streams (CDC)** output.

### 📁 Expected File Directory Structure
Store your `.jsonl` files in partitioned directory paths (e.g., partitioned by year/month/day/hour or grouped by source):

```text
data/
└── users/
    └── 2026/
        └── 08/
            └── 02/
                └── 19/
                    └── user_events_01.jsonl

```


### 📄 Expected Event Schema & Data Format
The pipeline expects JSONL (JSON Lines) files formatted according to standard MongoDB Change Streams (CDC) output.

1. INSERT Operation Example
```json
{
  "uuid": "evt-c4a7f8d9-219a-4b08-89fa-123456789abc",
  "source_timestamp": "2026-08-02T19:00:00Z",
  "read_timestamp": "2026-08-02T19:00:02Z",
  "source_metadata": {
    "change_type": "INSERT",
    "db": "production",
    "collection": "users"
  },
  "payload": {
    "_id": "usr_998124a",
    "firstname": "Alexis",
    "lastname": "Taylor",
    "email": "alexis.taylor@gmail.com",
    "phone": "+1-555-019-2831",
    "birthday": "1994-06-15",
    "gender": "female",
    "address": {
      "street": "742 Evergreen Terrace",
      "city": "Springfield",
      "country": "Germany"
    }
  }
}
```

2. UPDATE Operation Example
```json
{
  "uuid": "evt-d5b8e9f0-320b-5c19-90ab-234567890def",
  "source_timestamp": "2026-08-02T19:02:15Z",
  "read_timestamp": "2026-08-02T19:02:16Z",
  "source_metadata": {
    "change_type": "UPDATE",
    "db": "production",
    "collection": "users"
  },
  "payload": {
    "_id": "usr_998124a",
    "firstname": "Alexis",
    "lastname": "Taylor",
    "email": "alexis.taylor@gmail.com",
    "phone": "+1-555-019-2831",
    "birthday": "1994-06-15",
    "gender": "female",
    "address": {
      "street": "100 Innovation Way",
      "city": "Berlin",
      "country": "Germany"
    }
  }
}
```

3. DELETE Operation Example
> Note: DELETE events require only the primary identifier _id inside the payload. All PII and profile attributes are omitted.

```json
{
  "uuid": "evt-e6c9f0a1-431c-6d20-01bc-345678901ghi",
  "source_timestamp": "2026-08-02T19:05:00Z",
  "read_timestamp": "2026-08-02T19:05:01Z",
  "source_metadata": {
    "change_type": "DELETE",
    "db": "production",
    "collection": "users"
  },
  "payload": {
    "_id": "usr_998124a"
  }
}
```

🤖 AI Collaboration Log
This repository was bootstrapped, configured, and architected in collaboration with Gemini. Gemini served as an AI co-engineer across the following tasks:

- **Comprehensive README:** Co-authored project setup guides, step-by-step CLI execution instructions, and annotated change stream event schema examples (`INSERT`, `UPDATE`, `DELETE`).
- **Hands-on Problem Solving:** Assisted with active troubleshooting and bug fixing throughout development—resolving script errors, CLI argument parsing issues, and dataset directory pathing.
- **Project Organization:** Helped clean up, standardise, and modularise the project structure (src/data_cdc/ modules vs tests/), ensuring clean separation of concerns between extraction, transformation, utilities, and execution.
- * **Fix PR Testing:** Assisted in the fix and cleanup of GitHub Actions workflow (`.github/workflows/pr-checks.yml`) to automatically run the `pytest` suite on every Pull Request to ensure test greenness before merging.
