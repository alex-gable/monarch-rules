# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Tools for analyzing Monarch Money transaction rules to find duplicates, unused rules, and consolidation opportunities.

## Commands

```bash
# Setup database (run after placing rules.json in inputs/)
uv run python src/python/setup_db.py

# Analysis
uv run python src/python/analyze_rules.py all        # Full report
uv run python src/python/analyze_rules.py summary    # Stats only
uv run python src/python/analyze_rules.py duplicates # Find duplicates
uv run python src/python/analyze_rules.py unused     # Find stale rules
uv run python src/python/analyze_rules.py consolidate # Find merge opportunities
```

## Slash Commands

- `/monarch-setup` - Create database from inputs/rules.json
- `/monarch-all` - Full analysis with remediation recommendations
- `/monarch-summary`, `/monarch-duplicates`, `/monarch-unused`, `/monarch-consolidate` - Individual analyses
- `/monarch-query <SQL>` - Run custom queries against reports/monarch.duckdb

## Project Structure

- `inputs/` - Place rules.json here (gitignored)
- `reports/` - Generated outputs: monarch.duckdb, analysis_report.md (gitignored)
- `src/python/` - Python scripts (setup_db.py, analyze_rules.py)
- `src/sql/` - SQL queries used by scripts

## Data Model

The `rules` table in DuckDB has these columns:
- `id`, `ord` - Rule ID and priority order
- `m_val`, `m_val_lower`, `m_op` - Merchant criteria (value, lowercase, operator)
- `mn_val`, `mn_val_lower`, `mn_op` - Merchant name criteria
- `os_val`, `use_orig_stmt` - Original statement criteria
- `amt_op`, `amt_val`, `amt_is_expense` - Amount criteria
- `category`, `cat_id`, `cat_icon` - Category action
- `merchant_action`, `merch_id` - Merchant rename action
- `tag_count`, `tag_name` - Tags
- `last_applied`, `recent_ct` - Usage stats
