# 🧪 Test Data Generator

This directory contains utility scripts to produce synthetic Change Data Capture (CDC) events for testing, local development, and benchmarking.

---

## 🚀 How to Generate Test Data

Run the generator directly using python or poetry:

```bash
# Generate default sample under data/users/2026/02/05/16/events-001.jsonl
poetry run python examples/generate_sample_cdc.py

# Customize target folder or volume
poetry run python examples/generate_sample_cdc.py --base-dir data/users --users 1000
```
