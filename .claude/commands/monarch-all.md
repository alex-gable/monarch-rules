Run the complete Monarch Money rules analysis and provide remediation recommendations.

1. Execute: `uv run python src/python/analyze_rules.py all`

2. After reviewing the output, provide a summary with **prioritized remediation steps**:

   **Priority 1 - Quick Wins (duplicates to remove):**
   - List exact duplicate rules that can be safely deleted
   - For each, specify which rule ID to keep vs remove

   **Priority 2 - Cleanup (unused rules to review):**
   - Rules never applied may indicate typos or obsolete merchants
   - Stale rules (>180 days) may no longer be relevant
   - Recommend: review and delete or update

   **Priority 3 - Consolidation (rules to merge):**
   - Groups of rules for same category that could use `contains` instead of multiple `eq` rules
   - Fuzzy matches that suggest merchant name variations
   - Recommend: create one rule with broader matching, delete the rest

3. Format recommendations as actionable items the user can take in Monarch Money's UI.
