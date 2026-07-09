from __future__ import annotations

from pathlib import Path
from typing import Any

from .yaml_io import load_yaml_mapping, yaml_files

REQUIRED_TOP_LEVEL = {"folio", "pdf_page", "section", "objects", "text_regions"}


class VisualAnnotationValidationError(ValueError):
    def __init__(self, errors: list[str]) -> None:
        super().__init__("; ".join(errors))
        self.errors = errors


def _is_nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _validate_bbox(value: Any, prefix: str, errors: list[str]) -> None:
    if not isinstance(value, list) or len(value) != 4:
        errors.append(f"{prefix}.bbox must be a four-number list")
        return
    if not all(isinstance(item, int | float) for item in value):
        errors.append(f"{prefix}.bbox must contain only numbers")
        return
    x0, y0, x1, y1 = [float(item) for item in value]
    if not all(0.0 <= item <= 1.0 for item in (x0, y0, x1, y1)):
        errors.append(f"{prefix}.bbox coordinates must be normalized from 0.0 to 1.0")
    if not x0 < x1 or not y0 < y1:
        errors.append(f"{prefix}.bbox must satisfy x0 < x1 and y0 < y1")


def validate_visual_annotation_data(data: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []

    missing = sorted(REQUIRED_TOP_LEVEL - set(data))
    for field in missing:
        errors.append(f"missing required field: {field}")

    folio = data.get("folio")
    if not _is_nonempty_string(folio):
        errors.append("folio must be a non-empty string")

    if not isinstance(data.get("pdf_page"), int):
        errors.append("pdf_page must be an integer")

    if not _is_nonempty_string(data.get("section")):
        errors.append("section must be a non-empty string")

    objects = data.get("objects")
    object_ids: set[str] = set()
    object_types: dict[str, str] = {}
    if not isinstance(objects, list):
        errors.append("objects must be a list")
    else:
        for index, obj in enumerate(objects):
            prefix = f"objects[{index}]"
            if not isinstance(obj, dict):
                errors.append(f"{prefix} must be a mapping")
                continue
            object_id = obj.get("object_id")
            if not _is_nonempty_string(object_id):
                errors.append(f"{prefix}.object_id must be a non-empty string")
            elif object_id in object_ids:
                errors.append(f"duplicate object_id: {object_id}")
            else:
                object_ids.add(object_id)
            if not _is_nonempty_string(obj.get("type")):
                errors.append(f"{prefix}.type must be a non-empty string")
            elif _is_nonempty_string(object_id):
                object_types[object_id] = obj["type"]
            _validate_bbox(obj.get("bbox"), prefix, errors)

    text_regions = data.get("text_regions")
    region_ids: set[str] = set()
    if not isinstance(text_regions, list):
        errors.append("text_regions must be a list")
    else:
        for index, region in enumerate(text_regions):
            prefix = f"text_regions[{index}]"
            if not isinstance(region, dict):
                errors.append(f"{prefix} must be a mapping")
                continue
            region_id = region.get("region_id")
            if not _is_nonempty_string(region_id):
                errors.append(f"{prefix}.region_id must be a non-empty string")
            elif region_id in region_ids:
                errors.append(f"duplicate region_id: {region_id}")
            else:
                region_ids.add(region_id)
            if not _is_nonempty_string(region.get("type")):
                errors.append(f"{prefix}.type must be a non-empty string")
            loci = region.get("loci")
            if not isinstance(loci, list) or not loci:
                errors.append(f"{prefix}.loci must be a non-empty list")
            else:
                for locus in loci:
                    if not _is_nonempty_string(locus):
                        errors.append(f"{prefix}.loci entries must be non-empty strings")
                    elif isinstance(folio, str) and not locus.startswith(f"{folio}."):
                        errors.append(
                            f"{prefix}.locus {locus!r} does not belong to "
                            f"folio {folio!r}"
                        )
            nearest_object_id = region.get("nearest_object_id")
            if nearest_object_id is not None and nearest_object_id not in object_ids:
                errors.append(f"{prefix}.nearest_object_id references an unknown object")

    return {
        "valid": not errors,
        "errors": errors,
        "folio": folio if isinstance(folio, str) else None,
        "object_types": object_types,
    }


def load_visual_annotation(path: str | Path) -> dict[str, Any]:
    data = load_yaml_mapping(path)
    result = validate_visual_annotation_data(data)
    if not result["valid"]:
        raise VisualAnnotationValidationError(result["errors"])
    return data


def validate_visual_annotation_file(path: str | Path) -> dict[str, Any]:
    try:
        data = load_yaml_mapping(path)
    except ValueError as exc:
        return {"valid": False, "errors": [str(exc)], "folio": None, "path": str(path)}

    result = validate_visual_annotation_data(data)
    result["path"] = str(path)
    return result


def validate_visual_annotation_registry(path: str | Path) -> dict[str, Any]:
    errors: list[str] = []
    entries: list[dict[str, Any]] = []

    try:
        files = yaml_files(path)
    except ValueError as exc:
        return {"valid": False, "errors": [str(exc)], "annotations": []}

    for file_path in files:
        result = validate_visual_annotation_file(file_path)
        entries.append(result)
        errors.extend(f"{file_path}: {error}" for error in result["errors"])

    return {
        "valid": not errors,
        "errors": errors,
        "annotations": entries,
    }


def load_visual_annotations(path: str | Path) -> list[dict[str, Any]]:
    validation = validate_visual_annotation_registry(path)
    if not validation["valid"]:
        raise VisualAnnotationValidationError(validation["errors"])
    return [
        load_visual_annotation(entry["path"]) | {"_path": entry["path"]}
        for entry in validation["annotations"]
    ]


def annotations_by_folio(annotations: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {annotation["folio"]: annotation for annotation in annotations}
