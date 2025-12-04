# Monarch Money Rules Analyzer

Analyze and optimize Monarch Money transaction rules for duplicates, unused rules, and consolidation opportunities.

## Setup

```bash
# Install dependencies
uv add duckdb rapidfuzz

# Place your rules.json export in inputs/
cp /path/to/rules.json inputs/

# Create the database
uv run python src/python/setup_db.py
```

## Usage

### CLI

```bash
# Full analysis with markdown report
uv run python src/python/analyze_rules.py all

# Individual analyses
uv run python src/python/analyze_rules.py summary
uv run python src/python/analyze_rules.py duplicates
uv run python src/python/analyze_rules.py unused
uv run python src/python/analyze_rules.py consolidate
```

### Claude Code Slash Commands

| Command | Description |
|---------|-------------|
| `/monarch-setup` | Create/refresh the database |
| `/monarch-all` | Full analysis with remediation recommendations |
| `/monarch-summary` | View summary statistics |
| `/monarch-duplicates` | Find duplicate rules |
| `/monarch-unused` | Find stale/unused rules |
| `/monarch-consolidate` | Find merge opportunities |
| `/monarch-query` | Run custom SQL queries |

## Project Structure

```
monarch/
├── inputs/           # Place rules.json here (gitignored)
├── reports/          # Analysis outputs (gitignored)
├── src/
│   ├── python/       # Python scripts
│   │   ├── setup_db.py
│   │   └── analyze_rules.py
│   └── sql/          # SQL queries
│       ├── create_tables.sql
│       ├── duplicates.sql
│       ├── unused.sql
│       ├── consolidate.sql
│       └── summary.sql
└── .claude/
    └── commands/     # Slash commands for Claude Code
```

## Exporting Rules from Monarch Money

1. Open Monarch Money web app
2. Open browser DevTools (F12) → Network tab
3. Navigate to Settings → Rules
4. Find the GraphQL request containing `transactionRules`
5. Copy the response JSON to `inputs/rules.json`
