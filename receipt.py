"""Synthetic simulation score reconciliation."""
import argparse
import json
from pathlib import Path


def evaluate(doc):
    if not isinstance(doc, dict) or set(doc) != {"rows", "reported_profit_cents"}:
        raise ValueError("expected rows and reported_profit_cents")
    rows, reported = doc["rows"], doc["reported_profit_cents"]
    if not isinstance(rows, list) or not rows or type(reported) is not int:
        raise ValueError("expected nonempty rows and integer profit cents")
    required = {"day", "opening", "received", "sold", "spoiled", "closing",
                "revenue_cents", "expense_cents"}
    prior = profit = 0
    issues = []
    for day, row in enumerate(rows, start=1):
        if not isinstance(row, dict) or set(row) != required:
            raise ValueError(f"invalid fields on row {day}")
        if any(type(v) is not int or v < 0 for v in row.values()):
            raise ValueError(f"expected nonnegative integers on row {day}")
        if row["day"] != day:
            raise ValueError("days must be consecutive, starting at one")
        if day > 1 and row["opening"] != prior:
            issues.append({"day": day, "kind": "carry_forward_mismatch"})
        available = row["opening"] + row["received"]
        if row["sold"] + row["spoiled"] > available:
            issues.append({"day": day, "kind": "overdrawn_stock"})
        if available - row["sold"] - row["spoiled"] != row["closing"]:
            issues.append({"day": day, "kind": "closing_mismatch"})
        prior = row["closing"]
        profit += row["revenue_cents"] - row["expense_cents"]
    if profit != reported:
        issues.append({"kind": "profit_mismatch"})
    return {"status": "HOLD" if issues else "PASS", "issues": issues,
            "reported_profit_cents": reported, "ledger_profit_cents": profit}


def unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError(f"duplicate JSON key: {k}")
        result[k] = v
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("fixture", type=Path)
    args = cli.parse_args()
    try:
        result = evaluate(json.loads(args.fixture.read_text(encoding="utf-8"),
                                     object_pairs_hook=unique))
    except (ValueError, OSError, RecursionError) as exc:
        cli.exit(2, f"Invalid fixture: {exc}\n")
    print(json.dumps(result, sort_keys=True, indent=2))
    return int(result["status"] == "HOLD")


if __name__ == "__main__":
    raise SystemExit(main())
