#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from voynich_research.ai_visual_review import AI_COLUMNS, audit_record, load_ai_reviews, load_schema


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit EXP-001B-AI outputs for schema and prohibited inference.")
    parser.add_argument("--input", type=Path, default=Path("experiments/EXP-001B-AI/ai_visual_reviews.csv"))
    parser.add_argument("--schema", type=Path, default=Path("experiments/EXP-001B-AI/ai_visual_review.schema.json"))
    parser.add_argument("--report", type=Path, default=Path("experiments/EXP-001B-AI/audit_report.json"))
    args = parser.parse_args()
    try:
        records = load_ai_reviews(args.input)
    except (ValueError, TypeError) as exc:
        result = {"valid": False, "record_count": 0, "errors": [str(exc)]}
    else:
        schema = load_schema(args.schema)
        row_errors = {record["review_id"]: audit_record(record, schema) for record in records}
        row_errors = {key: value for key, value in row_errors.items() if value}
        result = {"valid": not row_errors, "record_count": len(records), "invalid_record_count": len(row_errors), "row_errors": row_errors}
    args.report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
