#!/usr/bin/env python3
from __future__ import annotations

import argparse
import base64
import csv
import json
import mimetypes
import os
from pathlib import Path
from typing import Any

from voynich_research.ai_visual_review import load_ai_reviews


ROOT = Path(__file__).resolve().parents[1]
REVIEWS = ROOT / "experiments/EXP-001B-AI/ai_visual_reviews.csv"
MAPPING = ROOT / "experiments/EXP-001B/review_packet/private_review_mapping.json"
OUTPUT = ROOT / "experiments/EXP-001B-AI/skeptic_reviews.csv"
SKEPTIC_COLUMNS = (
    "review_id", "skeptic_model", "over_interpretation", "species_guessing",
    "object_function_guessing", "text_meaning_guessing", "origin_provenance_guessing",
    "counting_uncertainty", "non_allowed_classes", "excessive_confidence",
    "recommended_status", "recommended_confidence_ceiling", "disagreement_notes",
)
SKEPTIC_SCHEMA = {
    "type": "object", "additionalProperties": False, "required": list(SKEPTIC_COLUMNS),
    "properties": {
        "review_id": {"type": "string"}, "skeptic_model": {"type": "string"},
        **{field: {"type": "boolean"} for field in SKEPTIC_COLUMNS[2:10]},
        "recommended_status": {"type": "string", "enum": ["reviewed", "conflict", "blocked"]},
        "recommended_confidence_ceiling": {"type": "number", "minimum": 0, "maximum": 1},
        "disagreement_notes": {"type": "string"},
    },
}


def data_url(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def skeptic_prompt(review: dict[str, Any], model: str) -> str:
    safe_review = {key: value for key, value in review.items() if key not in {"raw_model_response_path"}}
    return (
        "Act as an adversarial visual-review auditor. Compare the supplied image with the morphology-only review JSON. "
        "Flag over-interpretation, species guessing, object-function guessing, text-meaning guessing, origin/provenance guessing, "
        "counting uncertainty, non-allowed classes, and excessive confidence. Do not identify anything yourself. Do not infer meaning, "
        "language, origin, function, provenance, or taxonomy. Preserve uncertainty. Return exact schema JSON only.\n"
        f"review_id={review['review_id']}\nskeptic_model={model}\nReview JSON:\n{json.dumps(safe_review, ensure_ascii=False)}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a bounded skeptic pass over EXP-001B-AI reviews.")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--review-id")
    parser.add_argument("--herbal-only", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--model", required=True)
    parser.add_argument("--skip-existing", action="store_true", help="Skip review IDs already present in skeptic output.")
    args = parser.parse_args()
    if not (args.limit is not None or args.review_id or args.herbal_only):
        parser.error("refusing full skeptic pass: explicitly pass --limit, --review-id, or --herbal-only")
    reviews = load_ai_reviews(REVIEWS)
    if args.review_id:
        reviews = [row for row in reviews if row["review_id"] == args.review_id]
    if args.herbal_only:
        mapping = json.loads(MAPPING.read_text(encoding="utf-8"))["records"]
        ids = {row["review_id"] for row in mapping if row["section"] == "herbal" and row["role"] == "comparison"}
        reviews = [row for row in reviews if row["review_id"] in ids]
    if args.limit is not None:
        reviews = reviews[:args.limit]
    if args.skip_existing and OUTPUT.exists():
        with OUTPUT.open(encoding="utf-8-sig", newline="") as handle:
            completed_ids = {row["review_id"] for row in csv.DictReader(handle)}
        reviews = [row for row in reviews if row["review_id"] not in completed_ids]
    if args.dry_run:
        print(json.dumps({"dry_run": True, "selected_review_ids": [row["review_id"] for row in reviews]}))
        return 0
    if not reviews:
        print(json.dumps({"completed": 0, "skipped_existing": True, "message": "no unreconciled AI reviews match the requested subset"}))
        return 0
    if not os.environ.get("OPENAI_API_KEY"):
        raise SystemExit("OPENAI_API_KEY is missing; no API requests were sent")
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise SystemExit("openai package is not installed; install requirements.txt") from exc
    existing: set[str] = set()
    if OUTPUT.exists():
        with OUTPUT.open(encoding="utf-8-sig", newline="") as handle:
            existing = {row["review_id"] for row in csv.DictReader(handle)}
    client = OpenAI()
    with OUTPUT.open("a", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=SKEPTIC_COLUMNS)
        if OUTPUT.stat().st_size == 0:
            writer.writeheader()
        for review in reviews:
            if review["review_id"] in existing:
                raise RuntimeError(f"skeptic review already exists: {review['review_id']}")
            image = ROOT / review["image_locator"]
            response = client.responses.create(
                model=args.model,
                input=[{"role": "user", "content": [
                    {"type": "input_text", "text": skeptic_prompt(review, args.model)},
                    {"type": "input_image", "image_url": data_url(image), "detail": "high"},
                ]}],
                text={"format": {"type": "json_schema", "name": "exp001b_ai_skeptic", "strict": True, "schema": SKEPTIC_SCHEMA}},
            )
            record = json.loads(response.output_text)
            if record["review_id"] != review["review_id"] or record["skeptic_model"] != args.model:
                raise RuntimeError("skeptic altered immutable context")
            writer.writerow({key: (str(value).lower() if isinstance(value, bool) else value) for key, value in record.items()})
    print(json.dumps({"completed": len(reviews), "output": str(OUTPUT)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
