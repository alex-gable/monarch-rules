Run a custom SQL query against the Monarch Money rules database.

Usage: /monarch-query SELECT * FROM rules WHERE category = 'Coffee Shops'

Available tables:
- `rules` - Main flattened rules table
- `categories` - Lookup table of unique categories
- `merchants` - Lookup table of unique merchants

Rules table columns:
- id, ord (order/priority)
- m_op, m_val, m_val_lower (merchantCriteria)
- mn_op, mn_val, mn_val_lower (merchantNameCriteria)
- os_val, use_orig_stmt (originalStatementCriteria)
- amt_op, amt_val, amt_is_expense (amountCriteria)
- cat_id, category, cat_icon (setCategoryAction)
- merch_id, merchant_action (setMerchantAction)
- tag_count, tag_name (addTagsAction)
- last_applied, recent_ct (usage stats)
- account_filter_count

Execute using: `duckdb reports/monarch.duckdb -c "YOUR_QUERY"`

$ARGUMENTS
