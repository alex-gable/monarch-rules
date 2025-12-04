Find consolidation opportunities - rules that could be merged.

Execute this DuckDB query against reports/monarch.duckdb:

```sql
SELECT category, count(*) as rule_count,
  list(coalesce(m_val, mn_val, os_val)) as match_values
FROM rules WHERE category IS NOT NULL
GROUP BY category HAVING rule_count > 2
ORDER BY rule_count DESC;
```

Or run: `uv run python src/python/analyze_rules.py consolidate`

The Python script also includes fuzzy matching to find similar merchant names that could be combined into a single rule using "contains" instead of multiple "eq" rules.
