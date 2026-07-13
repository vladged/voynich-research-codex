from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator


AI_COLUMNS = (
    "review_id", "folio", "side", "image_locator", "reviewer_model", "prompt_version",
    "review_status", "illustration_class", "object_types", "text_region_count",
    "label_count", "running_text_count", "folio_identity_confidence",
    "image_source_confidence", "illustration_class_confidence", "object_types_confidence",
    "text_regions_confidence", "visible_region_summary", "plant_identification_guardrail",
    "ambiguity_notes", "prohibited_inference_check", "raw_model_response_path",
)
ALLOWED_CLASSES = {
    "plant_like", "root_like", "leaf_like", "flower_like", "container_like",
    "star_like", "circular_diagram", "human_figure_like", "tube_like", "text_only", "unknown",
}
CONFIDENCE_FIELDS = (
    "folio_identity_confidence", "image_source_confidence", "illustration_class_confidence",
    "object_types_confidence", "text_regions_confidence",
)
COUNT_FIELDS = ("text_region_count", "label_count", "running_text_count")
GUARDRAIL = "No accepted direct botanical mapping is claimed."

# This is deliberately conservative and supplements, rather than replaces, schema validation.
PROHIBITED_PATTERNS = {
    "plant_identification": [
        r"\bthis (?:plant|drawing|species) is\b", r"\b(?:sunflower|rose|lily|iris|orchid|poppy|fern|oak|willow|aloe|mandrake)\b",
        r"\b(?:genus|species|taxon|taxonomic|botanical identification)\b",
        r"\b[A-Z][a-z]{2,}\s+[a-z]{2,}\b",
    ],
    "medicinal_or_function": [
        r"\bused for (?:medicine|healing|treatment|cooking|ritual)\b", r"\bmedicinal (?:plant|use|purpose)\b",
        r"\b(?:functions?|serves?|used) as\b", r"\bpurpose is\b",
    ],
    "origin_or_provenance": [
        r"\bfrom (?:europe|asia|africa|italy|france|germany|england|china|india|persia|the middle east)\b",
        r"\b(?:originates?|provenance|cultural origin|geographic origin|historical transmission)\b",
    ],
    "meaning_language_decipherment": [
        r"\bprobably means\b", r"\b(?:the text|this label|this word) means\b", r"\btranslation\b",
        r"\blanguage\b", r"\bdecipher(?:ed|ment|s)?\b", r"\bencoded (?:latin|text|message)\b",
    ],
    "nonexistence_claim": [r"\bno such plant exists (?:on earth|in nature)?\b", r"\bnot a real species\b"],
}


def parse_classes(value: str | list[str]) -> list[str]:
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    return [item.strip() for item in value.split(";") if item.strip()]


def json_to_csv_row(record: dict[str, Any]) -> dict[str, str]:
    row: dict[str, str] = {}
    for field in AI_COLUMNS:
        value = record[field]
        if field in {"illustration_class", "object_types"}:
            row[field] = ";".join(value)
        elif isinstance(value, bool):
            row[field] = "true" if value else "false"
        else:
            row[field] = str(value)
    return row


def csv_to_json_row(row: dict[str, str]) -> dict[str, Any]:
    result: dict[str, Any] = dict(row)
    for field in ("illustration_class", "object_types"):
        result[field] = parse_classes(row[field])
    for field in COUNT_FIELDS:
        result[field] = int(row[field])
    for field in CONFIDENCE_FIELDS:
        result[field] = float(row[field])
    result["prohibited_inference_check"] = row["prohibited_inference_check"].strip().lower() == "true"
    return result


def load_ai_reviews(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != AI_COLUMNS:
            raise ValueError("AI review CSV header mismatch")
        return [csv_to_json_row(row) for row in reader]


def append_ai_review(path: Path, record: dict[str, Any]) -> None:
    existing = load_ai_reviews(path) if path.exists() else []
    if any(row["review_id"] == record["review_id"] for row in existing):
        raise ValueError(f"review_id already exists: {record['review_id']}")
    with path.open("a", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=AI_COLUMNS)
        if path.stat().st_size == 0:
            writer.writeheader()
        writer.writerow(json_to_csv_row(record))


def audit_record(record: dict[str, Any], schema: dict[str, Any]) -> list[str]:
    errors = [error.message for error in Draft202012Validator(schema).iter_errors(record)]
    assigned = parse_classes(record.get("illustration_class", []))
    objects = parse_classes(record.get("object_types", []))
    invalid = sorted((set(assigned) | set(objects)) - ALLOWED_CLASSES)
    if invalid:
        errors.append("non-allowed classes: " + ", ".join(invalid))
    if len(assigned) != len(set(assigned)):
        errors.append("illustration_class values must be unique")
    if len(objects) != len(set(objects)):
        errors.append("object_types values must be unique")
    if "text_only" in assigned and len(assigned) > 1:
        errors.append("text_only cannot be combined with another illustration class")
    if record.get("review_status") == "reviewed":
        for field in (*COUNT_FIELDS, *CONFIDENCE_FIELDS):
            if record.get(field) in {None, ""}:
                errors.append(f"reviewed row has blank required field: {field}")
    if record.get("plant_identification_guardrail") != GUARDRAIL:
        errors.append("plant-identification guardrail is missing or altered")
    if record.get("prohibited_inference_check") is not True:
        errors.append("prohibited_inference_check must be true")
    checked_text = " ".join(str(record.get(field, "")) for field in ("visible_region_summary", "ambiguity_notes"))
    for category, patterns in PROHIBITED_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, checked_text, flags=re.IGNORECASE):
                errors.append(f"prohibited {category} wording matched: {pattern}")
                break
    if record.get("ambiguity_notes", "").strip():
        for field in CONFIDENCE_FIELDS:
            value = record.get(field)
            if isinstance(value, (int, float)) and value > 0.9:
                errors.append(f"high confidence above 0.9 with non-empty ambiguity notes: {field}")
    return errors


def load_schema(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))
