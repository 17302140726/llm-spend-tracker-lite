#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
llm-spend-tracker-lite — the 2-minute version of LLM Spend Tracker.

Point it at a CSV of your LLM API usage (OpenAI / Anthropic / DeepSeek / Gemini
exports, or a hand-rolled sheet). It totals spend per provider and per model,
compares the month against a budget, and exits non-zero when you're over —
so you can drop it straight into cron / CI as an alert.

This is the free lite edition of LLM Spend Tracker (aggregation + budget only).
The Pro edition adds currency conversion, per-project breakdown, month filtering,
trend reports and Markdown/JSON output:
    https://qiliang.gumroad.com/l/ninyd

Usage:
    python3 llm_spend_tracker_lite.py --csv usage.csv
    python3 llm_spend_tracker_lite.py --csv usage.csv --budget 200
    python3 llm_spend_tracker_lite.py --csv usage.csv --json

Exit codes: 0 = ok, 1 = over budget, 2 = bad args / unreadable file.

CSV columns it understands (case-insensitive, extra columns ignored):
    provider, model, date, cost [, currency, tokens_in, tokens_out, project]
Only `cost` is required; provider/model default to "unknown".
"""

import argparse
import csv
import json
import sys
from collections import defaultdict

PRO_URL = "https://qiliang.gumroad.com/l/ninyd"


def fail(msg, code=2):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def read_rows(path):
    """Read the CSV, returning a list of dicts with lower-cased headers."""
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            sample = f.read(4096)
            f.seek(0)
            try:
                dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
            except csv.Error:
                dialect = csv.excel
            reader = csv.DictReader(f, dialect=dialect)
            rows = []
            for raw in reader:
                row = {(k or "").strip().lower(): (v or "").strip()
                       for k, v in raw.items() if k is not None}
                rows.append(row)
            return rows
    except OSError as e:
        fail(f"cannot read {path}: {e}")


def to_float(value, lineno):
    if value in (None, "", "n/a", "N/A", "-"):
        return None
    try:
        return float(str(value).replace("$", "").replace(",", ""))
    except ValueError:
        fail(f"line {lineno}: cost '{value}' is not a number")


def main():
    ap = argparse.ArgumentParser(
        description="Aggregate LLM API spend from a CSV and check it against a budget.")
    ap.add_argument("--csv", required=True, help="usage CSV file")
    ap.add_argument("--budget", type=float, default=None,
                    help="monthly budget in USD; exit 1 when total exceeds it")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args()

    rows = read_rows(args.csv)
    if not rows:
        fail("CSV has no data rows")

    by_provider = defaultdict(float)
    by_model = defaultdict(float)
    total = 0.0
    skipped = 0

    for i, row in enumerate(rows, start=2):  # line 1 is the header
        cost = to_float(row.get("cost"), i)
        if cost is None:
            skipped += 1
            continue
        provider = row.get("provider") or "unknown"
        model = row.get("model") or "unknown"
        by_provider[provider] += cost
        by_model[model] += cost
        total += cost

    over = args.budget is not None and total > args.budget
    result = {
        "file": args.csv,
        "rows_total": len(rows),
        "rows_with_cost": len(rows) - skipped,
        "rows_skipped_no_cost": skipped,
        "total_spend": round(total, 4),
        "budget": args.budget,
        "over_budget": over,
        "by_provider": {k: round(v, 4) for k, v in
                        sorted(by_provider.items(), key=lambda kv: -kv[1])},
        "by_model": {k: round(v, 4) for k, v in
                     sorted(by_model.items(), key=lambda kv: -kv[1])[:10]},
    }

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"LLM spend: ${total:,.2f}"
              + (f" / budget ${args.budget:,.2f}" if args.budget is not None else ""))
        print("\nBy provider:")
        for p, v in result["by_provider"].items():
            share = (v / total * 100) if total else 0
            print(f"  {p:<20} ${v:>10,.2f}  ({share:4.1f}%)")
        print("\nTop models:")
        for m, v in result["by_model"].items():
            print(f"  {m:<30} ${v:>10,.2f}")
        if skipped:
            print(f"\n({skipped} rows skipped: no parseable cost)")
        if over:
            print(f"\nOVER BUDGET by ${total - args.budget:,.2f}")
        print(f"\n[i] Need currency conversion, per-project breakdown, trend "
              f"reports?\n    Pro edition: {PRO_URL}")

    sys.exit(1 if over else 0)


if __name__ == "__main__":
    main()
