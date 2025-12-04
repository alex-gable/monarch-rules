-- Find unused or stale rules (never applied or >180 days)
SELECT id, m_val, mn_val, category, last_applied,
  date_diff('day', last_applied, current_date) as days_stale
FROM rules
WHERE last_applied IS NULL OR date_diff('day', last_applied, current_date) > 180
ORDER BY days_stale DESC NULLS FIRST;
