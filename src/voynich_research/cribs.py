from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from .yaml_io import load_yaml_mapping, yaml_files

CRIB_ID_RE = re.compile(r"^C\d{4,}$")
ALLOWED_STATUSES = {"proposed", "active", "rejected", "superseded", "archived"}
ACTIVE_STATUSES = {"proposed", "active"}
ALLOWED_CONFIDENCE = {"low", "medium", "high", "unknown"}
REQUIRED_TOP_LEVEL = {
    "crib_id",
    "status",
    "source",
    "context",
    "candidate_meanings",
    "evidence",
    "confidence",
    "assumptions",
    "created_by",
}
REQUIRED_CONTEXT = {
    "section",
    "currier_language",
    "visual_region",
    "visual_object",
    "relation",
}


class CribValidationError(ValueError):
    def __init__(self, errors: list[str]) -> None:
        super().__init__("; ".join(errors))
        self.errors = errors


def _is_nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def crib_token_sequence(crib: dict[str, Any]) -> tuple[str, ...]:
    source = crib.get("source", {})
    token = source.get("token") if isinstance(source, dict) else None
    tokens = source.get("tokens") if isinstance(source, dict) else None

    if isinstance(tokens, list):
        return tuple(str(item) for item in tokens if str(item))
    if isinstance(token, str):
        return tuple(part for part in token.split() if part)
    return ()


def validate_crib_data(data: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []

    missing = sorted(REQUIRED_TOP_LEVEL - set(data))
    for field in missing:
        errors.append(f"missing required field: {field}")

    crib_id = data.get("crib_id")
    if not _is_nonempty_string(crib_id):
        errors.append("crib_id must be a non-empty string")
    elif not CRIB_ID_RE.match(crib_id):
        errors.append("crib_id must match C followed by at least four digits")

    status = data.get("status")
    if status not in ALLOWED_STATUSES:
        errors.append(f"status must be one of: {', '.join(sorted(ALLOWED_STATUSES))}")

    source = data.get("source")
    if not isinstance(source, dict):
        errors.append("source must be a mapping")
    else:
        for field in ("folio", "locus"):
            if not _is_nonempty_string(source.get(field)):
                errors.append(f"source.{field} must be a non-empty string")
        if not crib_token_sequence(data):
            errors.append("source.token or source.tokens must contain at least one token")
        pdf_page = source.get("pdf_page")
        if pdf_page is not None and not isinstance(pdf_page, int):
            errors.append("source.pdf_page must be an integer when present")

    context = data.get("context")
    if not isinstance(context, dict):
        errors.append("context must be a mapping")
    else:
        for field in sorted(REQUIRED_CONTEXT):
            if field not in context:
                errors.append(f"missing required field: context.{field}")
            elif not _is_nonempty_string(context.get(field)):
                errors.append(f"context.{field} must be a non-empty string")

    candidate_meanings = data.get("candidate_meanings")
    if not isinstance(candidate_meanings, list) or not candidate_meanings:
        errors.append("candidate_meanings must be a non-empty list")
    else:
        for index, candidate in enumerate(candidate_meanings):
            prefix = f"candidate_meanings[{index}]"
            if not isinstance(candidate, dict):
                errors.append(f"{prefix} must be a mapping")
                continue
            if not _is_nonempty_string(candidate.get("meaning")):
                errors.append(f"{prefix}.meaning must be a non-empty string")
            prior_weight = candidate.get("prior_weight")
            if not isinstance(prior_weight, int | float) or not 0 <= prior_weight <= 1:
                errors.append(f"{prefix}.prior_weight must be a number from 0.0 to 1.0")

    evidence = data.get("evidence")
    if not isinstance(evidence, dict):
        errors.append("evidence must be a mapping")
    else:
        for field in ("positive", "negative"):
            if field not in evidence:
                errors.append(f"missing required field: evidence.{field}")
            elif not isinstance(evidence.get(field), list):
                errors.append(f"evidence.{field} must be a list")

    confidence = data.get("confidence")
    if confidence not in ALLOWED_CONFIDENCE:
        errors.append(f"confidence must be one of: {', '.join(sorted(ALLOWED_CONFIDENCE))}")

    assumptions = data.get("assumptions")
    if not isinstance(assumptions, list) or not all(
        _is_nonempty_string(item) for item in assumptions
    ):
        errors.append("assumptions must be a list of non-empty strings")

    if not _is_nonempty_string(data.get("created_by")):
        errors.append("created_by must be a non-empty string")

    notes = data.get("notes")
    if notes is not None and not isinstance(notes, str):
        errors.append("notes must be a string when present")

    return {
        "valid": not errors,
        "errors": errors,
        "crib_id": crib_id if isinstance(crib_id, str) else None,
    }


def load_crib(path: str | Path) -> dict[str, Any]:
    data = load_yaml_mapping(path)
    result = validate_crib_data(data)
    if not result["valid"]:
        raise CribValidationError(result["errors"])
    return data


def validate_crib_file(path: str | Path) -> dict[str, Any]:
    try:
        data = load_yaml_mapping(path)
    except ValueError as exc:
        return {"valid": False, "errors": [str(exc)], "crib_id": None, "path": str(path)}

    result = validate_crib_data(data)
    result["path"] = str(path)
    return result


def validate_crib_registry(path: str | Path) -> dict[str, Any]:
    errors: list[str] = []
    entries: list[dict[str, Any]] = []
    seen: dict[str, Path] = {}

    try:
        files = yaml_files(path)
    except ValueError as exc:
        return {"valid": False, "errors": [str(exc)], "cribs": []}

    for file_path in files:
        result = validate_crib_file(file_path)
        entries.append(result)
        errors.extend(f"{file_path}: {error}" for error in result["errors"])
        crib_id = result.get("crib_id")
        if isinstance(crib_id, str):
            if crib_id in seen:
                errors.append(f"duplicate crib_id {crib_id}: {seen[crib_id]} and {file_path}")
            else:
                seen[crib_id] = file_path

    return {
        "valid": not errors,
        "errors": errors,
        "cribs": entries,
    }


def load_crib_registry(path: str | Path) -> list[dict[str, Any]]:
    validation = validate_crib_registry(path)
    if not validation["valid"]:
        raise CribValidationError(validation["errors"])
    return [load_crib(entry["path"]) | {"_path": entry["path"]} for entry in validation["cribs"]]


def list_cribs(path: str | Path) -> dict[str, Any]:
    validation = validate_crib_registry(path)
    crib_summaries: list[dict[str, Any]] = []
    for entry in validation["cribs"]:
        if not entry["valid"]:
            crib_summaries.append(
                {
                    "path": entry["path"],
                    "valid": False,
                    "errors": entry["errors"],
                }
            )
            continue
        crib = load_yaml_mapping(entry["path"])
        crib_summaries.append(
            {
                "crib_id": crib["crib_id"],
                "status": crib["status"],
                "path": entry["path"],
                "token_sequence": list(crib_token_sequence(crib)),
                "candidate_meanings": [
                    candidate["meaning"] for candidate in crib["candidate_meanings"]
                ],
            }
        )

    return {
        "valid": validation["valid"],
        "errors": validation["errors"],
        "cribs": crib_summaries,
    }
