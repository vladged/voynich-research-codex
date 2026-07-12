import json
from pathlib import Path

from voynich_research.folio_image_metadata import (
    analyze_folio_image_metadata,
    create_csv_template,
    load_folio_image_metadata,
    shuffled_labels_within_section,
    validate_folio_image_metadata,
)


PILOT = Path("experiments/EXP-001/folio_image_metadata.json")
FULL = Path("experiments/EXP-001/full_folio_image_metadata.json")
VISUAL_REVIEW_EXAMPLES = Path("experiments/EXP-001/visual_review_template.csv")


def test_pilot_validates() -> None:
    assert validate_folio_image_metadata(PILOT) == {"valid": True, "record_count": 12, "errors": []}


def test_full_folio_metadata_validates() -> None:
    assert validate_folio_image_metadata(FULL) == {"valid": True, "record_count": 227, "errors": []}


def test_full_folio_metadata_preserves_unreviewed_image_uncertainty() -> None:
    records = load_folio_image_metadata(FULL)
    assert len(records) == 227
    assert all(record["has_image"] is None for record in records)
    assert all(record["annotation_status"] != "reviewed" for record in records)
    assert all("not independently verified" in record["section"]["notes"] for record in records)


def test_visual_review_examples_validate_and_are_marked_examples() -> None:
    assert validate_folio_image_metadata(VISUAL_REVIEW_EXAMPLES) == {
        "valid": True,
        "record_count": 3,
        "errors": [],
    }
    records = load_folio_image_metadata(VISUAL_REVIEW_EXAMPLES)
    assert all(record["annotation_status"] == "reviewed" for record in records)
    assert all("EXAMPLE ONLY" in record["notes"] for record in records)
    assert all(
        entry["confidence"] is not None
        for record in records
        for entry in record["uncertainty"].values()
    )


def test_reviewed_record_rejects_null_confidence(tmp_path: Path) -> None:
    record = load_folio_image_metadata(VISUAL_REVIEW_EXAMPLES)[0]
    record["uncertainty"]["object_types"]["confidence"] = None
    path = tmp_path / "reviewed-with-null-confidence.json"
    path.write_text(json.dumps({"records": [record]}), encoding="utf-8")
    result = validate_folio_image_metadata(path)
    assert not result["valid"]
    assert any("reviewed record has unknown confidence for object_types" in error for error in result["errors"])


def test_analysis_is_provisional_and_has_required_tables() -> None:
    result = analyze_folio_image_metadata(load_folio_image_metadata(PILOT))
    assert result["status"] == "provisional_observations_only"
    assert set(result["cross_tabs"]) >= {
        "currier_language_x_section",
        "currier_language_x_illustration_class",
        "currier_language_x_object_types",
        "currier_language_x_counts",
    }
    assert result["cross_tabs"]["currier_language_x_object_types"]["A"]["unavailable"] == 6


def test_shuffle_is_deterministic_and_within_section() -> None:
    records = load_folio_image_metadata(PILOT)
    first = shuffled_labels_within_section(records, permutations=3, seed=7)
    second = shuffled_labels_within_section(records, permutations=3, seed=7)
    assert first == second
    assert first["permutable_sections"]["herbal"] == 4


def test_create_csv_template(tmp_path: Path) -> None:
    path = create_csv_template(tmp_path / "metadata.csv")
    assert path.read_text(encoding="utf-8").startswith("folio,side,section,")


def test_duplicate_folio_side_is_rejected(tmp_path: Path) -> None:
    payload = json.loads(PILOT.read_text(encoding="utf-8"))
    payload["records"].append(payload["records"][0])
    path = tmp_path / "duplicate.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    result = validate_folio_image_metadata(path)
    assert not result["valid"]
    assert any("duplicate folio/side" in error for error in result["errors"])
