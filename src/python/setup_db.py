#!/usr/bin/env python3
"""Setup DuckDB database from Monarch Money rules.json"""
import duckdb
from pathlib import Path

def main():
    root = Path(__file__).parent.parent.parent  # src/python -> src -> monarch
    db_path = root / "reports" / "monarch.duckdb"
    sql_path = root / "src" / "sql" / "create_tables.sql"
    input_path = root / "inputs" / "rules.json"

    # Read SQL and substitute input path
    sql = sql_path.read_text()
    sql = sql.replace("$INPUT_PATH", str(input_path))

    with duckdb.connect(str(db_path)) as conn:
        conn.execute(sql)

        # Print summary
        result = conn.execute("SELECT count(*) FROM rules").fetchone()
        print(f"Created monarch.duckdb with {result[0]} rules")

        cats = conn.execute("SELECT count(*) FROM categories").fetchone()
        print(f"  - {cats[0]} unique categories")

        merchs = conn.execute("SELECT count(*) FROM merchants").fetchone()
        print(f"  - {merchs[0]} unique merchants")

if __name__ == "__main__":
    main()
