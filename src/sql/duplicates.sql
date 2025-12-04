-- Find rules with duplicate merchant values (case-insensitive)
SELECT m_val_lower, count(*) as cnt, list(id) as rule_ids, list(category) as categories
FROM rules WHERE m_val_lower IS NOT NULL
GROUP BY m_val_lower HAVING cnt > 1
ORDER BY cnt DESC;
