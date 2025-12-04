Find unused or stale rules (never applied or not applied in 180+ days).

Execute this DuckDB query against reports/monarch.duckdb:

```sql
SELECT id, m_val, mn_val, category, last_applied,
  date_diff('day', last_applied, current_date) as days_stale
FROM rules
WHERE last_applied IS NULL OR date_diff('day', last_applied, current_date) > 180
ORDER BY days_stale DESC NULLS FIRST;
```

Or run: `uv run python src/python/analyze_rules.py unused`

Stale rules may be candidates for removal if they no longer match any transactions.
