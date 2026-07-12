#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

from voynich_research.ai_visual_review import AI_COLUMNS, CONFIDENCE_FIELDS, json_to_csv_row, load_ai_reviews
from scripts.run_exp001b_ai_skeptic import SKEPTIC_COLUMNS


RECONCILED_COLUMNS = (*AI_COLUMNS, "reconciliation_status", "skeptic_disagreement_notes")
CRITICAL_FLAGS = ("over_interpretation", "species_guessing", "object_function_guessing", "text_meaning_guessing", "origin_provenance_guessing", "counting_uncertainty", "non_allowed_classes")


def truth(value: str | bool) -> bool:
    return value is True or str(value).strip().lower() == "true"


def reconcile_record(review: dict[str, Any], skeptic: dict[str, str]) -> dict[str, Any]:
    result = dict(review)
    flagged = [field for field in CRITICAL_FLAGS if truth(skeptic.get(field, "false"))]
    if flagged:
        result["review_status"] = "conflict"
        ceiling = min(float(skeptic.get("recommended_confidence_ceiling") or 0.6), 0.6)
        for field in CONFIDENCE_FIELDS:
            result[field] = min(float(result[field]), ceiling)
        status = "conflict_preserved"
    elif truth(skeptic.get("excessive_confidence", "false")):
        ceiling = float(skeptic.get("recommended_confidence_ceiling") or 0.9)
        for field in CONFIDENCE_FIELDS:
            result[field] = min(float(result[field]), ceiling)
        status = "confidence_lowered"
    else:
        status = "agreed_kept"
    result["reconciliation_status"] = status
    notes = skeptic.get("disagreement_notes", "").strip()
    flag_note = ", ".join(flagged)
    result["skeptic_disagreement_notes"] = "; ".join(part for part in (flag_note, notes) if part)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Reconcile EXP-001B-AI reviewer and skeptic outputs without touching canonical annotations.")
    parser.add_argument("--reviews", type=Path, default=Path("experiments/EXP-001B-AI/ai_visual_reviews.csv"))
    parser.add_argument("--skeptic", type=Path, default=Path("experiments/EXP-001B-AI/skeptic_reviews.csv"))
    parser.add_argument("--output", type=Path, default=Path("experiments/EXP-001B-AI/reconciled_ai_visual_reviews.csv"))
    args = parser.parse_args()
    reviews = load_ai_reviews(args.reviews)
    with args.skeptic.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != SKEPTIC_COLUMNS:
            raise SystemExit("skeptic CSV header mismatch")
        skeptic = {row["review_id"]: row for row in reader}
    missing = [row["review_id"] for row in reviews if row["review_id"] not in skeptic]
    if missing:
        raise SystemExit("missing skeptic rows: " + ", ".join(missing))
    reconciled = [reconcile_record(row, skeptic[row["review_id"]]) for row in reviews]
    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=RECONCILED_COLUMNS)
        writer.writeheader()
        for row in reconciled:
            base = json_to_csv_row(row)
            base.update({"reconciliation_status": row["reconciliation_status"], "skeptic_disagreement_notes": row["skeptic_disagreement_notes"]})
            writer.writerow(base)
    print(json.dumps({"reconciled": len(reconciled), "output": str(args.output), "canonical_updated": False}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
