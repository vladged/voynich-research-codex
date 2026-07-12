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


def test_pilot_validates() -> None:
    assert validate_folio_image_metadata(PILOT) == {"valid": True, "record_count": 12, "errors": []}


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
