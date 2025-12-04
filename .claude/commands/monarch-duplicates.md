Find duplicate rules that match the same merchant value (case-insensitive).

Execute this DuckDB query against reports/monarch.duckdb:

```sql
SELECT m_val_lower, count(*) as cnt, list(id) as rule_ids, list(category) as categories
FROM rules WHERE m_val_lower IS NOT NULL
GROUP BY m_val_lower HAVING cnt > 1
ORDER BY cnt DESC;
```

Or run: `uv run python src/python/analyze_rules.py duplicates`

Duplicates indicate rules that could be consolidated or removed.
