#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median
from typing import Any

from scripts.validate_exp001b_annotations import classes, validate


def label(record: dict[str, Any], field: str) -> str:
    value = record[field].get("value")
    return "unknown" if value in {None, ""} else str(value)


def nested_class_counts(rows: list[dict[str, Any]], first: str, second: str, class_field: str) -> dict[str, Any]:
    table: dict[str, dict[str, Counter[str]]] = defaultdict(lambda: defaultdict(Counter))
    for row in rows:
        for visual_class in row[class_field]:
            table[row[first]][row[second]][visual_class] += 1
    return {
        first_value: {
            second_value: dict(sorted(counts.items()))
            for second_value, counts in sorted(second_rows.items())
        }
        for first_value, second_rows in sorted(table.items())
    }


def numeric_summary(values: list[int]) -> dict[str, Any]:
    if not values:
        return {"n": 0, "min": None, "max": None, "mean": None, "median": None}
    return {"n": len(values), "min": min(values), "max": max(values), "mean": mean(values), "median": median(values)}


def analyze(annotation_path: Path, metadata_path: Path, manifest_path: Path, permutations: int = 1000, seed: int = 20260712) -> dict[str, Any]:
    validation = validate(annotation_path, manifest_path)
    if not validation["valid"]:
        raise ValueError("annotation validation failed: " + "; ".join(validation["errors"]))
    with annotation_path.open(encoding="utf-8-sig", newline="") as handle:
        annotations = [row for row in csv.DictReader(handle) if row["review_status"] == "reviewed"]
    metadata_payload = json.loads(metadata_path.read_text(encoding="utf-8"))
    metadata = {(row["folio"], row["side"]): row for row in metadata_payload["records"]}
    joined: list[dict[str, Any]] = []
    missing_metadata: list[str] = []
    for annotation in annotations:
        source = metadata.get((annotation["folio"], annotation["side"]))
        if source is None:
            missing_metadata.append(f"{annotation['folio']}/{annotation['side']}")
            continue
        joined.append({
            "folio": annotation["folio"],
            "side": annotation["side"],
            "section": label(source, "section"),
            "currier": label(source, "currier_language"),
            "hand": label(source, "hand"),
            "quire": label(source, "quire"),
            "illustration_class": classes(annotation["illustration_class"]),
            "object_types": classes(annotation["object_types"]),
            "label_count": int(annotation["label_count"]),
            "running_text_count": int(annotation["running_text_count"]),
        })

    herbal = [row for row in joined if row["section"] == "herbal" and row["currier"] in {"A", "B"}]
    herbal_classes: dict[str, Counter[str]] = {"A": Counter(), "B": Counter()}
    for row in herbal:
        herbal_classes[row["currier"]].update(row["illustration_class"])
    herbal_counts = {
        currier: {
            "reviewed_folios": sum(1 for row in herbal if row["currier"] == currier),
            "visual_class_counts": dict(sorted(herbal_classes[currier].items())),
            "label_count": numeric_summary([row["label_count"] for row in herbal if row["currier"] == currier]),
            "running_text_count": numeric_summary([row["running_text_count"] for row in herbal if row["currier"] == currier]),
        }
        for currier in ("A", "B")
    }

    by_section: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in joined:
        by_section[row["section"]].append(row)
    rng = random.Random(seed)
    controls: dict[str, Any] = {}
    for section, rows in sorted(by_section.items()):
        labels = [row["currier"] for row in rows]
        if not ({"A", "B"} <= set(labels)):
            continue
        # Preserve reviewed visual annotations and shuffle only imported A/B labels within section.
        examples: list[list[str]] = []
        for _ in range(permutations):
            shuffled = labels.copy()
            rng.shuffle(shuffled)
            if len(examples) < 5:
                examples.append(shuffled)
        controls[section] = {
            "reviewed_rows": len(rows),
            "A": labels.count("A"),
            "B": labels.count("B"),
            "permutations": permutations,
            "example_label_vectors": examples,
            "p_value": None,
            "note": "No test statistic or p-value is computed by this descriptive-stage script."
        }

    return {
        "status": "analyzed_descriptively" if joined else "blocked_no_reviewed_rows",
        "claim_level": "Level 1" if joined else "Level 0",
        "validation": validation,
        "join": {"reviewed_annotation_rows": len(annotations), "joined_rows": len(joined), "missing_metadata": missing_metadata},
        "limitations": [
            "Section, Currier, hand, and quire are imported SRC-004 metadata, not independently verified facts.",
            "Only rows explicitly marked reviewed are included.",
            "Counts are descriptive and cannot identify objects, meanings, languages, origins, or functions.",
            "No p-value is computed at this stage."
        ],
        "tables": {
            "section_x_currier_x_reviewed_illustration_class": nested_class_counts(joined, "section", "currier", "illustration_class"),
            "section_x_currier_x_object_types": nested_class_counts(joined, "section", "currier", "object_types"),
            "herbal_A_vs_B": herbal_counts,
            "hand_x_currier_x_visual_class": nested_class_counts(joined, "hand", "currier", "illustration_class"),
        },
        "within_section_shuffled_label_controls": {
            "seed": seed,
            "requested_permutations": permutations,
            "eligible_sections": sorted(controls),
            "sections": controls,
            "status": "run" if controls else "not_run_no_section_has_reviewed_A_and_B_rows",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Join and descriptively analyze reviewed EXP-001B annotations.")
    parser.add_argument("--annotations", type=Path, default=Path("experiments/EXP-001B/visual_annotations.csv"))
    parser.add_argument("--metadata", type=Path, default=Path("experiments/EXP-001/full_folio_image_metadata.json"))
    parser.add_argument("--manifest", type=Path, default=Path("experiments/EXP-001B/input_manifest.json"))
    parser.add_argument("--output", type=Path, default=Path("experiments/EXP-001B/descriptive_analysis.json"))
    args = parser.parse_args()
    result = analyze(args.annotations, args.metadata, args.manifest)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "reviewed": result["join"]["reviewed_annotation_rows"], "joined": result["join"]["joined_rows"], "output": str(args.output)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
