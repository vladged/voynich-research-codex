import csv
import json
from pathlib import Path

from PIL import Image

from scripts.generate_exp001b_review_packet import BLINDED_COLUMNS
from scripts.merge_exp001b_blinded_reviews import merge


PACKET = Path("experiments/EXP-001B/review_packet")
BLINDED = PACKET / "blinded_review.csv"
MAPPING = PACKET / "private_review_mapping.json"
TARGET = Path("experiments/EXP-001B/visual_annotations.csv")


def read_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader.fieldnames or []), list(reader)


def write_rows(path: Path, columns: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def test_blinded_packet_has_26_blank_queued_rows_and_no_imported_labels() -> None:
    columns, rows = read_rows(BLINDED)
    assert tuple(columns) == BLINDED_COLUMNS
    assert len(rows) == 26
    assert len({row["review_id"] for row in rows}) == 26
    assert set(columns).isdisjoint({"section", "currier_language", "hand", "quire"})
    annotation_fields = {
        "reviewer", "illustration_class", "object_types", "text_region_count",
        "label_count", "running_text_count", "folio_identity_confidence",
        "image_source_confidence", "illustration_class_confidence",
        "object_types_confidence", "text_regions_confidence", "notes",
    }
    assert all(row["review_status"] == "queued" for row in rows)
    assert all(not row[field] for row in rows for field in annotation_fields)


def test_private_mapping_is_complete_and_retains_source_metadata() -> None:
    _, rows = read_rows(BLINDED)
    mapping = json.loads(MAPPING.read_text(encoding="utf-8"))["records"]
    assert {row["review_id"] for row in rows} == {row["review_id"] for row in mapping}
    assert all({"folio", "side", "image_locator", "image_sha256", "pdf_page_index", "source_id", "section", "currier_language", "hand", "quire", "role"} <= row.keys() for row in mapping)


def test_contact_sheets_exist_and_have_expected_layout_counts() -> None:
    for filename in ("contact_sheet_herbal_12.png", "contact_sheet_remaining_14.png"):
        path = PACKET / filename
        assert path.is_file()
        with Image.open(path) as image:
            assert image.format == "PNG"
            assert image.width > 900
            assert image.height > 1500


def test_merge_rejects_reviewed_row_with_blank_required_fields(tmp_path: Path) -> None:
    columns, rows = read_rows(BLINDED)
    rows[0]["review_status"] = "reviewed"
    completed = tmp_path / "invalid-reviewed.csv"
    write_rows(completed, columns, rows)
    result = merge(completed, MAPPING, TARGET, write=False)
    assert not result["valid"]
    assert not result["written"]
    assert any("reviewed row has blank required fields" in error for error in result["errors"])


def test_blank_packet_dry_run_is_valid_and_does_not_write() -> None:
    before = TARGET.read_bytes()
    result = merge(BLINDED, MAPPING, TARGET, write=False)
    assert result == {"valid": True, "written": False, "merged_rows": 26, "reviewed_rows": 0, "errors": []}
    assert TARGET.read_bytes() == before
