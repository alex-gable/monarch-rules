#!/usr/bin/env python3
"""Analyze Monarch Money transaction rules for duplicates, unused rules, and consolidation opportunities."""
import argparse
import json
import duckdb
from pathlib import Path
from rapidfuzz import fuzz, process


ROOT = Path(__file__).parent.parent.parent  # src/python -> src -> monarch


def get_db():
    """Get database connection."""
    db_path = ROOT / "reports" / "monarch.duckdb"
    if not db_path.exists():
        print("Error: monarch.duckdb not found. Run 'uv run python src/python/setup_db.py' first.")
        exit(1)
    return duckdb.connect(str(db_path), read_only=True)


def run_sql_file(name: str) -> list[dict]:
    """Run a SQL file and return results as list of dicts."""
    sql_path = ROOT / "src" / "sql" / f"{name}.sql"
    sql = sql_path.read_text()

    with get_db() as conn:
        result = conn.execute(sql)
        columns = [desc[0] for desc in result.description]
        rows = result.fetchall()
        return [dict(zip(columns, row)) for row in rows]


def duplicates():
    """Find duplicate rules (same merchant value, case-insensitive)."""
    results = run_sql_file("duplicates")

    print(f"\n=== Duplicate Rules ({len(results)} groups) ===\n")
    for row in results:
        print(f"Merchant: '{row['m_val_lower']}'")
        print(f"  Count: {row['cnt']}")
        print(f"  Rule IDs: {row['rule_ids']}")
        print(f"  Categories: {row['categories']}")
        print()

    return results


def unused():
    """Find unused or stale rules."""
    results = run_sql_file("unused")

    never_applied = [r for r in results if r['last_applied'] is None]
    stale = [r for r in results if r['last_applied'] is not None]

    print(f"\n=== Unused Rules ({len(results)} total) ===\n")

    if never_applied:
        print(f"Never Applied ({len(never_applied)}):")
        for row in never_applied[:10]:  # Show first 10
            merchant = row['m_val'] or row['mn_val'] or '(no merchant)'
            print(f"  - {row['id']}: {merchant} -> {row['category']}")
        if len(never_applied) > 10:
            print(f"  ... and {len(never_applied) - 10} more")

    if stale:
        print(f"\nStale >180 days ({len(stale)}):")
        for row in stale[:10]:
            merchant = row['m_val'] or row['mn_val'] or '(no merchant)'
            print(f"  - {row['id']}: {merchant} -> {row['category']} (last: {row['last_applied']}, {row['days_stale']} days ago)")
        if len(stale) > 10:
            print(f"  ... and {len(stale) - 10} more")

    return results


def consolidate():
    """Find consolidation opportunities using SQL + fuzzy matching."""
    # First get SQL-based groupings
    sql_results = run_sql_file("consolidate")

    print(f"\n=== Consolidation Opportunities ===\n")
    print("Categories with 3+ rules:\n")

    for row in sql_results:
        print(f"{row['category']} ({row['rule_count']} rules):")
        values = row['match_values']
        for v in values[:5]:
            print(f"  - {v}")
        if len(values) > 5:
            print(f"  ... and {len(values) - 5} more")
        print()

    # Now do fuzzy matching to find similar merchants that could be merged
    print("\n=== Fuzzy Match Suggestions ===\n")

    with get_db() as conn:
        # Get all merchant values
        result = conn.execute("""
            SELECT id, coalesce(m_val, mn_val, os_val) as merchant, category
            FROM rules
            WHERE coalesce(m_val, mn_val, os_val) IS NOT NULL
        """)
        rows = result.fetchall()

    merchants = [row[1] for row in rows]
    seen_pairs = set()
    suggestions = []

    for i, m1 in enumerate(merchants):
        # Find similar merchants using fuzzy matching
        matches = process.extract(m1, merchants, scorer=fuzz.ratio, limit=5)
        for m2, score, idx in matches:
            if idx != i and score >= 80 and score < 100:
                pair = tuple(sorted([m1, m2]))
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    suggestions.append({
                        'merchant1': m1,
                        'merchant2': m2,
                        'score': score
                    })

    # Sort by score descending
    suggestions.sort(key=lambda x: x['score'], reverse=True)

    if suggestions:
        print(f"Found {len(suggestions)} similar merchant pairs (score >= 80):\n")
        for s in suggestions[:15]:
            print(f"  {s['score']}% similar: '{s['merchant1']}' <-> '{s['merchant2']}'")
        if len(suggestions) > 15:
            print(f"  ... and {len(suggestions) - 15} more")
    else:
        print("No fuzzy match suggestions found.")

    return {'sql_groups': sql_results, 'fuzzy_suggestions': suggestions}


def summary():
    """Print summary statistics."""
    results = run_sql_file("summary")
    row = results[0]

    print("\n=== Rules Database Summary ===\n")
    print(f"Total rules:        {row['total_rules']}")
    print(f"Unique categories:  {row['unique_categories']}")
    print(f"Unique merchants:   {row['unique_merchants']}")
    print(f"Never applied:      {row['never_applied']}")
    print(f"Stale (>180 days):  {row['stale_rules']}")
    print(f"No criteria:        {row['no_criteria']}")

    return row


def all_analyses():
    """Run all analyses and output markdown report."""
    # Collect data silently
    s = run_sql_file("summary")[0]
    d = run_sql_file("duplicates")
    u = run_sql_file("unused")
    c = run_sql_file("consolidate")

    # Get fuzzy matches
    with get_db() as conn:
        result = conn.execute("""
            SELECT id, coalesce(m_val, mn_val, os_val) as merchant, category
            FROM rules WHERE coalesce(m_val, mn_val, os_val) IS NOT NULL
        """)
        rows = result.fetchall()
    merchants = [row[1] for row in rows]
    seen_pairs = set()
    fuzzy = []
    for i, m1 in enumerate(merchants):
        matches = process.extract(m1, merchants, scorer=fuzz.ratio, limit=5)
        for m2, score, idx in matches:
            if idx != i and score >= 80 and score < 100:
                pair = tuple(sorted([m1, m2]))
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    fuzzy.append({'m1': m1, 'm2': m2, 'score': score})
    fuzzy.sort(key=lambda x: x['score'], reverse=True)

    # Generate markdown report
    md = []
    md.append("# Monarch Money Rules Analysis Report\n")

    # Summary
    md.append("## Summary\n")
    md.append(f"| Metric | Value |")
    md.append(f"|--------|-------|")
    md.append(f"| Total rules | {s['total_rules']} |")
    md.append(f"| Unique categories | {s['unique_categories']} |")
    md.append(f"| Unique merchants | {s['unique_merchants']} |")
    md.append(f"| Never applied | {s['never_applied']} |")
    md.append(f"| Stale (>180 days) | {s['stale_rules']} |")
    md.append(f"| No criteria | {s['no_criteria']} |")
    md.append("")

    # Duplicates
    md.append("## Duplicate Rules\n")
    if d:
        md.append(f"Found **{len(d)} groups** of duplicate rules:\n")
        md.append("| Merchant | Count | Rule IDs | Categories |")
        md.append("|----------|-------|----------|------------|")
        for row in d:
            cats = ', '.join(str(c) for c in row['categories'][:3])
            ids = ', '.join(str(i)[-6:] for i in row['rule_ids'][:3])  # Last 6 digits
            md.append(f"| {row['m_val_lower']} | {row['cnt']} | ...{ids} | {cats} |")
    else:
        md.append("No duplicates found.")
    md.append("")

    # Unused
    never_applied = [r for r in u if r['last_applied'] is None]
    stale = [r for r in u if r['last_applied'] is not None]

    md.append("## Unused Rules\n")
    md.append(f"### Never Applied ({len(never_applied)} rules)\n")
    if never_applied:
        md.append("| Rule ID | Merchant | Category |")
        md.append("|---------|----------|----------|")
        for row in never_applied[:15]:
            merchant = row['m_val'] or row['mn_val'] or '(none)'
            md.append(f"| ...{str(row['id'])[-6:]} | {merchant} | {row['category']} |")
        if len(never_applied) > 15:
            md.append(f"\n*...and {len(never_applied) - 15} more*\n")
    md.append("")

    md.append(f"### Stale >180 Days ({len(stale)} rules)\n")
    if stale:
        md.append("| Rule ID | Merchant | Category | Last Applied | Days Ago |")
        md.append("|---------|----------|----------|--------------|----------|")
        for row in stale[:15]:
            merchant = row['m_val'] or row['mn_val'] or '(none)'
            md.append(f"| ...{str(row['id'])[-6:]} | {merchant} | {row['category']} | {row['last_applied']} | {row['days_stale']} |")
        if len(stale) > 15:
            md.append(f"\n*...and {len(stale) - 15} more*\n")
    md.append("")

    # Consolidation
    md.append("## Consolidation Opportunities\n")
    md.append(f"### Categories with 3+ Rules ({len(c)} groups)\n")
    if c:
        md.append("| Category | Rule Count | Sample Merchants |")
        md.append("|----------|------------|------------------|")
        for row in c[:10]:
            samples = ', '.join(str(v)[:20] for v in row['match_values'][:3])
            md.append(f"| {row['category']} | {row['rule_count']} | {samples}... |")
    md.append("")

    md.append(f"### Fuzzy Match Suggestions ({len(fuzzy)} pairs)\n")
    if fuzzy:
        md.append("Similar merchant names that could be consolidated:\n")
        md.append("| Score | Merchant 1 | Merchant 2 |")
        md.append("|-------|------------|------------|")
        for f in fuzzy[:10]:
            md.append(f"| {f['score']}% | {f['m1']} | {f['m2']} |")
    md.append("")

    # Write markdown file
    report_path = ROOT / "reports" / "analysis_report.md"
    with open(report_path, 'w') as f:
        f.write('\n'.join(md))

    print('\n'.join(md))
    print(f"\n---\nReport saved to: {report_path}")


def main():
    parser = argparse.ArgumentParser(description="Analyze Monarch Money transaction rules")
    parser.add_argument('mode', choices=['duplicates', 'unused', 'consolidate', 'summary', 'all'],
                        help='Analysis mode to run')

    args = parser.parse_args()

    if args.mode == 'duplicates':
        duplicates()
    elif args.mode == 'unused':
        unused()
    elif args.mode == 'consolidate':
        consolidate()
    elif args.mode == 'summary':
        summary()
    elif args.mode == 'all':
        all_analyses()


if __name__ == "__main__":
    main()
