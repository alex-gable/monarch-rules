-- Find consolidation opportunities by category
SELECT category, count(*) as rule_count,
  list(coalesce(m_val, mn_val, os_val)) as match_values
FROM rules WHERE category IS NOT NULL
GROUP BY category HAVING rule_count > 2
ORDER BY rule_count DESC;
