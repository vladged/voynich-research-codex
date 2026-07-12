#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any


COLUMNS = (
    "folio", "side", "image_locator", "reviewer", "review_status",
    "illustration_class", "object_types", "text_region_count", "label_count",
    "running_text_count", "folio_identity_confidence", "image_source_confidence",
    "illustration_class_confidence", "object_types_confidence",
    "text_regions_confidence", "problems", "notes",
)
ALLOWED_CLASSES = {
    "plant_like", "root_like", "leaf_like", "flower_like", "container_like",
    "star_like", "circular_diagram", "human_figure_like", "tube_like",
    "text_only", "unknown",
}
STATUSES = {"queued", "in_progress", "reviewed", "blocked", "conflict"}
COUNT_FIELDS = ("text_region_count", "label_count", "running_text_count")
CONFIDENCE_FIELDS = (
    "folio_identity_confidence", "image_source_confidence",
    "illustration_class_confidence", "object_types_confidence",
    "text_regions_confidence",
)
VISUAL_FIELDS = ("illustration_class", "object_types", *COUNT_FIELDS, *CONFIDENCE_FIELDS)


def classes(value: str) -> list[str]:
    return [item.strip() for item in value.split(";") if item.strip()]


def validate(annotation_path: Path, manifest_path: Path) -> dict[str, Any]:
    errors: list[str] = []
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    selected = {(row["folio"], row["side"]): row for row in manifest["selected_records"]}
    with annotation_path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != COLUMNS:
            return {"valid": False, "record_count": 0, "reviewed_count": 0, "errors": ["CSV header does not match EXP-001B columns"]}
        rows = list(reader)

    seen: set[tuple[str, str]] = set()
    reviewed_count = 0
    for number, row in enumerate(rows, start=2):
        prefix = f"row {number}"
        key = (row["folio"], row["side"])
        if key in seen:
            errors.append(f"{prefix}: duplicate folio/side {key}")
        seen.add(key)
        expected = selected.get(key)
        if expected is None:
            errors.append(f"{prefix}: folio/side is not in input_manifest.json")
        elif row["image_locator"] != expected["image_locator"]:
            errors.append(f"{prefix}: image_locator differs from input manifest")
        if row["review_status"] not in STATUSES:
            errors.append(f"{prefix}: invalid review_status {row['review_status']!r}")

        assigned_classes = classes(row["illustration_class"])
        object_types = classes(row["object_types"])
        invalid = sorted((set(assigned_classes) | set(object_types)) - ALLOWED_CLASSES)
        if invalid:
            errors.append(f"{prefix}: disallowed visual classes: {', '.join(invalid)}")
        if len(assigned_classes) != len(set(assigned_classes)) or len(object_types) != len(set(object_types)):
            errors.append(f"{prefix}: visual classes must be unique")
        if "text_only" in assigned_classes and len(assigned_classes) > 1:
            errors.append(f"{prefix}: text_only cannot be combined with another illustration class")

        for field in COUNT_FIELDS:
            if row[field]:
                try:
                    if int(row[field]) < 0:
                        raise ValueError
                except ValueError:
                    errors.append(f"{prefix}: {field} must be a non-negative integer")
        for field in CONFIDENCE_FIELDS:
            if row[field]:
                try:
                    confidence = float(row[field])
                    if not 0 <= confidence <= 1:
                        raise ValueError
                except ValueError:
                    errors.append(f"{prefix}: {field} must be between 0 and 1")

        if row["review_status"] == "queued":
            if row["reviewer"] or any(row[field] for field in VISUAL_FIELDS):
                errors.append(f"{prefix}: queued rows must leave reviewer and visual fields blank")
        elif row["review_status"] == "reviewed":
            reviewed_count += 1
            required = ("reviewer", "illustration_class", *COUNT_FIELDS, *CONFIDENCE_FIELDS)
            missing = [field for field in required if row[field] == ""]
            if missing:
                errors.append(f"{prefix}: reviewed row has blank required fields: {', '.join(missing)}")
            if not Path(row["image_locator"]).is_file():
                errors.append(f"{prefix}: reviewed row image_locator does not resolve to a local file")

    missing_queue = sorted(set(selected) - seen)
    extra_queue = sorted(seen - set(selected))
    if missing_queue:
        errors.append(f"CSV is missing {len(missing_queue)} selected folio/side rows")
    if extra_queue:
        errors.append(f"CSV contains {len(extra_queue)} rows outside the selected queue")
    return {"valid": not errors, "record_count": len(rows), "reviewed_count": reviewed_count, "errors": errors}


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate EXP-001B visual annotations.")
    parser.add_argument("annotations", nargs="?", type=Path, default=Path("experiments/EXP-001B/visual_annotations.csv"))
    parser.add_argument("--manifest", type=Path, default=Path("experiments/EXP-001B/input_manifest.json"))
    args = parser.parse_args()
    result = validate(args.annotations, args.manifest)
    print(json.dumps(result, indent=2))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
