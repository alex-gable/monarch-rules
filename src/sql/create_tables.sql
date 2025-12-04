-- Materialize flattened rules table from JSON
-- Note: $INPUT_PATH is replaced by setup_db.py with the actual path
CREATE OR REPLACE TABLE rules AS
WITH raw AS (
  SELECT unnest(data.transactionRules) as r
  FROM read_json_auto('$INPUT_PATH')
)
SELECT
  r.id as id,
  r."order" as ord,
  r.merchantCriteria[1].operator as m_op,
  r.merchantCriteria[1].value as m_val,
  lower(r.merchantCriteria[1].value) as m_val_lower,
  r.merchantNameCriteria[1].operator as mn_op,
  r.merchantNameCriteria[1].value as mn_val,
  lower(r.merchantNameCriteria[1].value) as mn_val_lower,
  r.originalStatementCriteria[1].value as os_val,
  r.merchantCriteriaUseOriginalStatement as use_orig_stmt,
  r.amountCriteria.operator as amt_op,
  r.amountCriteria.value as amt_val,
  r.amountCriteria.isExpense as amt_is_expense,
  r.setCategoryAction.id as cat_id,
  r.setCategoryAction.name as category,
  r.setCategoryAction.icon as cat_icon,
  r.setMerchantAction.id as merch_id,
  r.setMerchantAction.name as merchant_action,
  len(r.addTagsAction) as tag_count,
  r.addTagsAction[1].name as tag_name,
  TRY_CAST(r.lastAppliedAt AS DATE) as last_applied,
  r.recentApplicationCount as recent_ct,
  len(r.accountIds) as account_filter_count
FROM raw;

-- Lookup tables
CREATE OR REPLACE TABLE categories AS
SELECT DISTINCT cat_id as id, category as name, cat_icon as icon
FROM rules WHERE cat_id IS NOT NULL;

CREATE OR REPLACE TABLE merchants AS
SELECT DISTINCT merch_id as id, merchant_action as name
FROM rules WHERE merch_id IS NOT NULL;
