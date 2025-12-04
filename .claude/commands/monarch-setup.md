Run the database setup script to create/refresh monarch.duckdb from rules.json.

Execute: `uv run python src/python/setup_db.py`

This materializes the JSON from `inputs/rules.json` into a flat DuckDB table at `reports/monarch.duckdb` for efficient querying.
