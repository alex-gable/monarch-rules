Show summary statistics for the Monarch Money rules database.

Execute this DuckDB query against reports/monarch.duckdb:

```sql
SELECT
  count(*) as total_rules,
  count(DISTINCT category) as unique_categories,
  count(DISTINCT merchant_action) as unique_merchants,
  count(*) FILTER (WHERE last_applied IS NULL) as never_applied,
  count(*) FILTER (WHERE date_diff('day', last_applied, current_date) > 180) as stale_rules,
  count(*) FILTER (WHERE m_val IS NULL AND mn_val IS NULL AND os_val IS NULL) as no_criteria
FROM rules;
```

Or run: `uv run python src/python/analyze_rules.py summary`
