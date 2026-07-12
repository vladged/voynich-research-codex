import csv
import hashlib
import json
from pathlib import Path

from scripts.validate_exp001b_annotations import validate
from scripts.analyze_exp001b_annotations import analyze


ANNOTATIONS = Path("experiments/EXP-001B/visual_annotations.csv")
MANIFEST = Path("experiments/EXP-001B/input_manifest.json")
RENDER_MANIFEST = Path("experiments/EXP-001B/render_manifest.json")


def test_prepared_annotation_queue_validates() -> None:
    assert validate(ANNOTATIONS, MANIFEST) == {
        "valid": True,
        "record_count": 26,
        "reviewed_count": 0,
        "errors": [],
    }


def test_reviewed_row_requires_completed_fields(tmp_path: Path) -> None:
    with ANNOTATIONS.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        fieldnames = reader.fieldnames
    rows[0]["review_status"] = "reviewed"
    output = tmp_path / "incomplete-reviewed.csv"
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    result = validate(output, MANIFEST)
    assert not result["valid"]
    assert result["reviewed_count"] == 1
    assert any("reviewed row has blank required fields" in error for error in result["errors"])


def test_imported_sampling_labels_are_not_reviewer_columns() -> None:
    with ANNOTATIONS.open(encoding="utf-8", newline="") as handle:
        columns = set(csv.DictReader(handle).fieldnames or [])
    assert columns.isdisjoint({"section", "currier_language", "hand", "quire"})


def test_selected_render_manifest_matches_queue_and_files() -> None:
    inputs = json.loads(MANIFEST.read_text(encoding="utf-8"))
    renders = json.loads(RENDER_MANIFEST.read_text(encoding="utf-8"))
    selected = {(row["folio"], row["side"]): row for row in inputs["selected_records"]}
    entries = {(row["folio"], row["side"]): row for row in renders["entries"]}
    assert selected.keys() == entries.keys()
    assert renders["rendering"] == {
        "script": "scripts/render_exp001b_selected.py",
        "pymupdf_version": "1.26.3",
        "dependency": "PyMuPDF==1.26.3",
        "page_index_basis": "Zero-based PDF page index copied from the EXP-001B selected-record mapping.",
        "matrix_scale_x": 2.0,
        "matrix_scale_y": 2.0,
        "alpha": False,
        "colorspace": "DeviceRGB",
        "output_filename_rule": "{folio}.png",
        "expected_width_px": 1224,
        "expected_height_px": 1584,
    }
    for key, entry in entries.items():
        assert entry["pdf_page_index"] == selected[key]["pdf_page_index"]
        image = Path(entry["output_path"])
        assert image.is_file()
        assert hashlib.sha256(image.read_bytes()).hexdigest() == entry["sha256"]


def test_analysis_stops_without_reviewed_rows() -> None:
    result = analyze(
        ANNOTATIONS,
        Path("experiments/EXP-001/full_folio_image_metadata.json"),
        MANIFEST,
        permutations=10,
    )
    assert result["status"] == "blocked_no_reviewed_rows"
    assert result["join"] == {"reviewed_annotation_rows": 0, "joined_rows": 0, "missing_metadata": []}
    assert result["tables"]["section_x_currier_x_reviewed_illustration_class"] == {}
    assert result["tables"]["section_x_currier_x_object_types"] == {}
    assert result["tables"]["hand_x_currier_x_visual_class"] == {}
    assert result["within_section_shuffled_label_controls"]["eligible_sections"] == []
    assert result["within_section_shuffled_label_controls"]["status"] == "not_run_no_section_has_reviewed_A_and_B_rows"
