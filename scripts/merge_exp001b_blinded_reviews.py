#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from scripts.generate_exp001b_review_packet import BLINDED_COLUMNS
from scripts.validate_exp001b_annotations import ALLOWED_CLASSES, CONFIDENCE_FIELDS, COUNT_FIELDS, classes


CANONICAL_COLUMNS = (
    "folio", "side", "image_locator", "reviewer", "review_status",
    "illustration_class", "object_types", "text_region_count", "label_count",
    "running_text_count", *CONFIDENCE_FIELDS, "problems", "notes",
)


def validate_completed_row(row: dict[str, str], number: int) -> list[str]:
    errors: list[str] = []
    if row["review_status"] not in {"queued", "in_progress", "reviewed", "blocked", "conflict"}:
        errors.append(f"row {number}: invalid review_status")
    assigned = classes(row["illustration_class"])
    objects = classes(row["object_types"])
    invalid = sorted((set(assigned) | set(objects)) - ALLOWED_CLASSES)
    if invalid:
        errors.append(f"row {number}: disallowed classes: {', '.join(invalid)}")
    if "text_only" in assigned and len(assigned) > 1:
        errors.append(f"row {number}: text_only cannot be combined with another illustration class")
    if row["review_status"] == "reviewed":
        required = ("reviewer", "illustration_class", *COUNT_FIELDS, *CONFIDENCE_FIELDS)
        missing = [field for field in required if not row[field].strip()]
        if missing:
            errors.append(f"row {number}: reviewed row has blank required fields: {', '.join(missing)}")
        for field in COUNT_FIELDS:
            try:
                if int(row[field]) < 0:
                    raise ValueError
            except ValueError:
                errors.append(f"row {number}: {field} must be a non-negative integer")
        for field in CONFIDENCE_FIELDS:
            try:
                if not 0 <= float(row[field]) <= 1:
                    raise ValueError
            except ValueError:
                errors.append(f"row {number}: {field} must be between 0 and 1")
    return errors


def merge(completed: Path, mapping_path: Path, target: Path, *, write: bool) -> dict:
    mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
    by_id = {row["review_id"]: row for row in mapping["records"]}
    with completed.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != BLINDED_COLUMNS:
            raise ValueError("completed CSV header does not match blinded review columns")
        completed_rows = list(reader)
    errors: list[str] = []
    seen: set[str] = set()
    merge_rows: dict[tuple[str, str], dict[str, str]] = {}
    for number, row in enumerate(completed_rows, start=2):
        review_id = row["review_id"]
        expected = by_id.get(review_id)
        if expected is None:
            errors.append(f"row {number}: unknown review_id {review_id!r}")
            continue
        if review_id in seen:
            errors.append(f"row {number}: duplicate review_id {review_id}")
        seen.add(review_id)
        for field in ("folio", "side", "image_locator"):
            if row[field] != expected[field]:
                errors.append(f"row {number}: {field} differs from private mapping")
        errors.extend(validate_completed_row(row, number))
        merge_rows[(row["folio"], row["side"])] = {field: row[field] for field in CANONICAL_COLUMNS}
    if seen != set(by_id):
        errors.append("completed CSV must contain every mapped review_id exactly once")
    if errors:
        return {"valid": False, "written": False, "merged_rows": 0, "errors": errors}

    with target.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        canonical = list(reader)
    if {(row["folio"], row["side"]) for row in canonical} != set(merge_rows):
        return {"valid": False, "written": False, "merged_rows": 0, "errors": ["canonical queue differs from private mapping"]}
    updated = [merge_rows[(row["folio"], row["side"])] for row in canonical]
    if write:
        with target.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=CANONICAL_COLUMNS)
            writer.writeheader()
            writer.writerows(updated)
    return {"valid": True, "written": write, "merged_rows": len(updated), "reviewed_rows": sum(row["review_status"] == "reviewed" for row in updated), "errors": []}


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate and merge completed blinded EXP-001B reviews.")
    parser.add_argument("completed", type=Path)
    parser.add_argument("--mapping", type=Path, default=Path("experiments/EXP-001B/review_packet/private_review_mapping.json"))
    parser.add_argument("--target", type=Path, default=Path("experiments/EXP-001B/visual_annotations.csv"))
    parser.add_argument("--write", action="store_true", help="Write only after a successful dry run.")
    args = parser.parse_args()
    result = merge(args.completed, args.mapping, args.target, write=args.write)
    print(json.dumps(result, indent=2))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
