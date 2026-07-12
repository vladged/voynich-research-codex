from __future__ import annotations

import csv
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

CSV_COLUMNS = (
    "folio", "side", "section", "currier_language", "hand", "quire",
    "image_source", "transcription_source", "has_image", "illustration_class",
    "object_types", "text_region_count", "label_count", "running_text_count",
    "annotation_status", "uncertainty", "notes",
)
JSON_COLUMNS = {
    "section", "currier_language", "hand", "quire", "image_source",
    "transcription_source", "illustration_class", "object_types", "uncertainty",
}
NULLABLE_COLUMNS = {
    "has_image", "text_region_count", "label_count", "running_text_count",
}


def create_csv_template(path: str | Path, *, overwrite: bool = False) -> Path:
    output = Path(path)
    if output.exists() and not overwrite:
        raise FileExistsError(f"refusing to overwrite existing file: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as handle:
        csv.writer(handle).writerow(CSV_COLUMNS)
    return output


def _decode_csv_value(column: str, value: str) -> Any:
    value = value.strip()
    if column in JSON_COLUMNS:
        return json.loads(value)
    if column in NULLABLE_COLUMNS:
        if value == "":
            return None
        if column == "has_image":
            if value.lower() not in {"true", "false"}:
                raise ValueError("has_image must be true, false, or blank")
            return value.lower() == "true"
        return int(value)
    return value


def load_folio_image_metadata(path: str | Path) -> list[dict[str, Any]]:
    source = Path(path)
    if source.suffix.lower() == ".json":
        data = json.loads(source.read_text(encoding="utf-8"))
        records = data.get("records") if isinstance(data, dict) else data
        if not isinstance(records, list):
            raise ValueError("JSON metadata must be a list or an object with a records list")
        if not all(isinstance(record, dict) for record in records):
            raise ValueError("every metadata record must be an object")
        return records
    if source.suffix.lower() != ".csv":
        raise ValueError("metadata path must end in .json or .csv")
    with source.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != CSV_COLUMNS:
            raise ValueError("CSV header does not match the required folio metadata columns")
        records: list[dict[str, Any]] = []
        for row_number, row in enumerate(reader, start=2):
            try:
                records.append({key: _decode_csv_value(key, value or "") for key, value in row.items()})
            except (ValueError, json.JSONDecodeError) as exc:
                raise ValueError(f"CSV row {row_number}: {exc}") from exc
        return records


def validate_folio_image_metadata(
    path: str | Path,
    schema_path: str | Path = "schemas/folio_image_metadata.schema.json",
) -> dict[str, Any]:
    try:
        records = load_folio_image_metadata(path)
        schema = json.loads(Path(schema_path).read_text(encoding="utf-8"))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        return {"valid": False, "record_count": 0, "errors": [str(exc)]}

    validator = Draft202012Validator(schema)
    errors: list[str] = []
    seen: set[tuple[str, str]] = set()
    for index, record in enumerate(records):
        for error in sorted(validator.iter_errors(record), key=lambda item: list(item.path)):
            location = ".".join(str(part) for part in error.path)
            errors.append(f"records[{index}]" + (f".{location}" if location else "") + f": {error.message}")
        key = (str(record.get("folio", "")), str(record.get("side", "")))
        if key in seen:
            errors.append(f"records[{index}]: duplicate folio/side {key[0]!r}/{key[1]!r}")
        seen.add(key)
        if record.get("annotation_status") == "reviewed":
            unverified = [
                name for name, entry in record.get("uncertainty", {}).items()
                if isinstance(entry, dict) and entry.get("confidence") is None
            ]
            if unverified:
                errors.append(f"records[{index}]: reviewed record has unknown confidence for {', '.join(unverified)}")
    return {"valid": not errors, "record_count": len(records), "errors": errors}


def _value(record: dict[str, Any], field: str) -> str:
    value = record.get(field)
    if isinstance(value, dict):
        value = value.get("value")
    return "unknown" if value in {None, ""} else str(value)


def _cross_tab(records: list[dict[str, Any]], field: str, *, explode: bool = False) -> dict[str, dict[str, int]]:
    table: dict[str, Counter[str]] = defaultdict(Counter)
    for record in records:
        language = _value(record, "currier_language")
        raw = record.get(field)
        values = raw if explode and isinstance(raw, list) else [_value(record, field)]
        if not values:
            values = ["unavailable"]
        for value in values:
            table[language][str(value)] += 1
    columns = sorted({column for row in table.values() for column in row})
    return {language: {column: counts[column] for column in columns} for language, counts in sorted(table.items())}


def analyze_folio_image_metadata(records: list[dict[str, Any]]) -> dict[str, Any]:
    count_fields: dict[str, dict[str, dict[str, int]]] = {}
    for field in ("label_count", "running_text_count"):
        table: dict[str, Counter[str]] = defaultdict(Counter)
        for record in records:
            language = _value(record, "currier_language")
            value = record.get(field)
            table[language]["unavailable" if value is None else str(value)] += 1
        columns = sorted({column for row in table.values() for column in row})
        count_fields[field] = {
            language: {column: counts[column] for column in columns}
            for language, counts in sorted(table.items())
        }
    return {
        "status": "provisional_observations_only",
        "record_count": len(records),
        "limitations": [
            "Currier, section, hand, quire, and illustration labels may be imported from an unverified transcription source.",
            "The pilot is purposive and is not representative of the manuscript.",
            "Cross-tabs are counts, not evidence of meaning, causation, language identity, or object identification.",
        ],
        "cross_tabs": {
            "currier_language_x_has_image": _cross_tab(records, "has_image"),
            "currier_language_x_section": _cross_tab(records, "section"),
            "currier_language_x_illustration_class": _cross_tab(records, "illustration_class", explode=True),
            "currier_language_x_object_types": _cross_tab(records, "object_types", explode=True),
            "currier_language_x_counts": count_fields,
        },
    }


def shuffled_labels_within_section(
    records: list[dict[str, Any]], *, permutations: int = 1000, seed: int = 20260711,
) -> dict[str, Any]:
    rng = random.Random(seed)
    groups: dict[str, list[int]] = defaultdict(list)
    labels = [_value(record, "currier_language") for record in records]
    for index, record in enumerate(records):
        groups[_value(record, "section")].append(index)
    permutable = {section: indexes for section, indexes in groups.items() if len({labels[i] for i in indexes}) > 1}
    examples: list[list[str]] = []
    for _ in range(permutations):
        shuffled = labels.copy()
        for indexes in permutable.values():
            values = [shuffled[index] for index in indexes]
            rng.shuffle(values)
            for index, value in zip(indexes, values, strict=True):
                shuffled[index] = value
        if len(examples) < 5:
            examples.append(shuffled)
    return {
        "status": "control_plan_and_deterministic_shuffle_check",
        "seed": seed,
        "requested_permutations": permutations,
        "permutable_sections": {key: len(value) for key, value in sorted(permutable.items())},
        "nonpermutable_sections": {key: len(value) for key, value in sorted(groups.items()) if key not in permutable},
        "example_label_vectors": examples,
        "next_statistic": "Predeclare an association statistic after the full folio universe is assembled; compare it with this within-section null distribution.",
        "limitation": "The 12-record purposive pilot may have few or no sections containing both A and B; in that case the shuffled control is structurally uninformative.",
    }
