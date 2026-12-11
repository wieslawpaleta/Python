# Video Game Session Data Engineering Pipeline

An end-to-end **Python + SQLite** data engineering project that ingests raw video game session data from CSV and JSON files, validates and quarantines bad records, upserts clean records idempotently, models a star schema (`dim_players`, `dim_games`, `fact_sessions`), and runs automated data quality assertions before committing changes.

## Architecture & Pipeline Stages
1. **Ingestion (`loaders.py`):** Reads raw game session records from `data/raw_sessions.csv` and `data/raw_events.json` using Python's standard library (`csv`, `json`).
2. **Validation, Quarantine & Staging (`pipeline.py`):** Trims whitespace, sends invalid rows (such as non-positive durations or negative scores) to `quarantine_sessions`, and upserts valid rows into `staging_sessions` using `ON CONFLICT(session_id) DO UPDATE`.
3. **Star Schema Modeling (`pipeline.py`):** Populates `dim_players` and `dim_games` with unique entities and links session metrics in `fact_sessions` via foreign keys.
4. **Gold Summary & Quality Gate (`pipeline.py`, `quality_checks.py`):** Rebuilds `gold_game_metrics` and executes `run_quality_checks(cursor)` to verify non-empty facts, valid ranges, and zero orphan foreign keys before `conn.commit()`.

## Project Structure
- `loaders.py` — CSV and JSON session loader functions.
- `pipeline.py` — Main pipeline orchestrating table creation, validation, star schema updates, gold metrics, and quality checks.
- `quality_checks.py` — Automated SQL data quality assertions that fail loudly on bad data.
- `inspect_db.py` — Helper script to inspect staged and quarantined rows in `game_pipeline.db`.
- `data/raw_sessions.csv` — Sample raw CSV session batch.
- `data/raw_events.json` — Sample raw JSON session batch.

## How to Run
```bash
python pipeline.py
python inspect_db.py