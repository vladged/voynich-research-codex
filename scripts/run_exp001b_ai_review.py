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

from jsonschema import Draft202012Validator

from voynich_research.ai_visual_review import append_ai_review, load_schema


ROOT = Path(__file__).resolve().parents[1]
BLINDED = ROOT / "experiments/EXP-001B/review_packet/blinded_review.csv"
PRIVATE_MAPPING = ROOT / "experiments/EXP-001B/review_packet/private_review_mapping.json"
SCHEMA_PATH = ROOT / "experiments/EXP-001B-AI/ai_visual_review.schema.json"
PROMPT_PATH = ROOT / "experiments/EXP-001B-AI/prompt_version_001.md"
OUTPUT = ROOT / "experiments/EXP-001B-AI/ai_visual_reviews.csv"
RAW_DIR = ROOT / "experiments/EXP-001B-AI/raw_responses"

SAFE_CONTEXT_FIELDS = ("review_id", "folio", "side", "image_locator", "reviewer_model", "prompt_version", "raw_model_response_path")
FORBIDDEN_METADATA_FIELDS = {"currier_language", "section", "hand", "quire", "transcription", "transcription_text"}


def load_blinded_rows() -> list[dict[str, str]]:
    with BLINDED.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        forbidden = FORBIDDEN_METADATA_FIELDS & set(reader.fieldnames or [])
        if forbidden:
            raise RuntimeError("blinded CSV exposes forbidden metadata: " + ", ".join(sorted(forbidden)))
        return list(reader)


def select_rows(rows: list[dict[str, str]], *, review_id: str | None, herbal_only: bool, limit: int | None) -> list[dict[str, str]]:
    selected = [row for row in rows if row["review_status"] == "queued"]
    if review_id:
        selected = [row for row in selected if row["review_id"] == review_id]
    if herbal_only:
        private = json.loads(PRIVATE_MAPPING.read_text(encoding="utf-8"))["records"]
        herbal_ids = {row["review_id"] for row in private if row["section"] == "herbal" and row["role"] == "comparison"}
        selected = [row for row in selected if row["review_id"] in herbal_ids]
    if limit is not None:
        selected = selected[:limit]
    return selected


def neutral_context(row: dict[str, str], model: str, raw_path: Path) -> dict[str, str]:
    context = {
        "review_id": row["review_id"], "folio": row["folio"], "side": row["side"],
        "image_locator": row["image_locator"], "reviewer_model": model,
        "prompt_version": "001", "raw_model_response_path": raw_path.as_posix(),
    }
    assert set(context) == set(SAFE_CONTEXT_FIELDS)
    return context


def image_data_url(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def request_review(client: Any, model: str, prompt: str, schema: dict[str, Any], context: dict[str, str], image_path: Path) -> Any:
    request_text = prompt + "\n\nNeutral request context (copy exactly):\n" + json.dumps(context, ensure_ascii=False)
    return client.responses.create(
        model=model,
        input=[{"role": "user", "content": [
            {"type": "input_text", "text": request_text},
            {"type": "input_image", "image_url": image_data_url(image_path), "detail": "high"},
        ]}],
        text={"format": {"type": "json_schema", "name": "exp001b_ai_visual_review", "strict": True, "schema": schema}},
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Run bounded, blinded EXP-001B AI visual reviews.")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--review-id")
    parser.add_argument("--herbal-only", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--model", required=True)
    parser.add_argument("--skip-existing", action="store_true", help="Skip review IDs already present in the normalized output.")
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")
    if not (args.limit is not None or args.review_id or args.herbal_only):
        parser.error("refusing full review: explicitly pass --limit, --review-id, or --herbal-only")
    rows = select_rows(load_blinded_rows(), review_id=args.review_id, herbal_only=args.herbal_only, limit=args.limit)
    if args.skip_existing and OUTPUT.exists():
        with OUTPUT.open(encoding="utf-8-sig", newline="") as handle:
            existing = {row["review_id"] for row in csv.DictReader(handle)}
        rows = [row for row in rows if row["review_id"] not in existing]
    if not rows:
        print(json.dumps({"completed": 0, "skipped_existing": True, "message": "no unreviewed rows match the requested subset"}))
        return 0
    if args.dry_run:
        print(json.dumps({"dry_run": True, "model": args.model, "selected_review_ids": [row["review_id"] for row in rows]}))
        return 0
    if not os.environ.get("OPENAI_API_KEY"):
        raise SystemExit("OPENAI_API_KEY is missing; no API requests were sent")
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise SystemExit("openai package is not installed; install requirements.txt") from exc

    schema = load_schema(SCHEMA_PATH)
    prompt = PROMPT_PATH.read_text(encoding="utf-8")
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    client = OpenAI()
    completed = 0
    for row in rows:
        raw_path = RAW_DIR / f"{row['review_id']}.json"
        context = neutral_context(row, args.model, raw_path.relative_to(ROOT))
        image_path = ROOT / row["image_locator"]
        if not image_path.is_file():
            raise SystemExit(f"image missing for {row['review_id']}: {image_path}")
        response = request_review(client, args.model, prompt, schema, context, image_path)
        raw_payload = response.model_dump(mode="json")
        raw_path.write_text(json.dumps(raw_payload, indent=2) + "\n", encoding="utf-8")
        record = json.loads(response.output_text)
        for field, expected in context.items():
            if record.get(field) != expected:
                raise RuntimeError(f"model altered neutral context field {field} for {row['review_id']}")
        errors = list(Draft202012Validator(schema).iter_errors(record))
        if errors:
            raise RuntimeError(f"schema validation failed for {row['review_id']}: {errors[0].message}")
        append_ai_review(OUTPUT, record)
        completed += 1
    print(json.dumps({"completed": completed, "model": args.model, "output": str(OUTPUT)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
