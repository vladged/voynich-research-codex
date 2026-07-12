from __future__ import annotations

import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from voynich_research.corpus import Corpus
from voynich_research.ivtff import PARSER_VERSION


ROOT = Path(__file__).resolve().parents[2]
TRANSCRIPTION = ROOT / "data/raw/ZL3b-n.txt"
IMAGE_MANIFEST = ROOT / "data/derived/pilot_botanical_alignment/manifest.json"
OUTPUT = ROOT / "experiments/EXP-001/full_folio_image_metadata.json"
DISTRIBUTIONS = ROOT / "experiments/EXP-001/full_folio_distributions.json"
TRANSCRIPTION_VERSION = "3b of 13/05/2025"
TRANSCRIPTION_SHA256 = "25920f0ff8f103f5a944f75533a0008e8e5458a1ac978669b3c9535a794af470"

SECTION_LABELS = {
    "A": "astronomical",
    "B": "biological",
    "C": "cosmological",
    "H": "herbal",
    "P": "pharmaceutical",
    "S": "marginal_stars",
    "T": "text_only",
    "Z": "zodiac",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def side_from_locus(folio: str) -> str:
    match = re.match(r"^f\d+(?P<side>[rv])", folio)
    return {"r": "recto", "v": "verso"}.get(match.group("side"), "unknown") if match else "unknown"


def uncertainty(confidence: float | None, basis: str, alternatives: list[str] | None = None) -> dict[str, Any]:
    return {"confidence": confidence, "basis": basis, "alternatives": alternatives or []}


def attributed(value: str | None, variable: str, *, mapped: bool = False) -> dict[str, Any]:
    note = f"Imported from SRC-004 IVTFF ${variable}; not independently verified."
    if mapped and value is not None:
        note = f"Conventional descriptive mapping of SRC-004 IVTFF ${variable}; not independently verified."
    return {"value": value, "source_id": "SRC-004", "notes": note}


def value(record: dict[str, Any], field: str) -> str:
    raw = record[field]["value"]
    return "unknown" if raw in {None, ""} else str(raw)


def one_way(records: list[dict[str, Any]], field: str) -> dict[str, int]:
    return dict(sorted(Counter(value(record, field) for record in records).items()))


def cross_tab(records: list[dict[str, Any]], row: str, column: str) -> dict[str, dict[str, int]]:
    table: dict[str, Counter[str]] = defaultdict(Counter)
    for record in records:
        table[value(record, row)][value(record, column)] += 1
    columns = sorted({key for counts in table.values() for key in counts})
    return {
        row_value: {column_value: counts[column_value] for column_value in columns}
        for row_value, counts in sorted(table.items())
    }


def build() -> tuple[dict[str, Any], dict[str, Any]]:
    actual_checksum = sha256(TRANSCRIPTION)
    if actual_checksum != TRANSCRIPTION_SHA256:
        raise RuntimeError(f"transcription checksum mismatch: {actual_checksum}")

    corpus = Corpus.from_path(TRANSCRIPTION, alternative_strategy="first", strict=False)
    image_data = json.loads(IMAGE_MANIFEST.read_text(encoding="utf-8"))
    image_entries = {entry["folio"]: entry for entry in image_data["folios"]}
    folios = sorted(set(corpus.pages) | set(image_entries))
    records: list[dict[str, Any]] = []

    for folio in folios:
        page = corpus.pages.get(folio)
        attributes = page.attributes if page else {}
        image = image_entries.get(folio)
        section_code = attributes.get("I")
        section = SECTION_LABELS.get(section_code, section_code)
        has_transcription = page is not None
        side = side_from_locus(folio)

        if image:
            image_source = {
                "source_id": "UNREGISTERED-LOCAL-PDF-DERIVATIVE",
                "locator": f"{image['png_path']}; PDF page index {image['pdf_page_index']}",
                "version": image_data.get("created_date"),
                "checksum": None,
            }
            image_basis = "One matching entry in the local render manifest; Yale image ID is null and the PDF derivative chain is unverified."
            folio_confidence = 0.85 if image.get("regions", {}).get("main_illustration_region", {}).get("status") == "clear" else 0.7
        else:
            image_source = {
                "source_id": "SRC-002",
                "locator": f"Yale MS 408 catalog; exact image locator for {folio} pending verification",
                "version": None,
                "checksum": None,
            }
            image_basis = "No matching local render-manifest entry; exact Yale image/IIIF locator not opened."
            folio_confidence = 0.5 if has_transcription else 0.2

        records.append({
            "folio": folio,
            "side": side,
            "section": attributed(SECTION_LABELS.get(section_code, section_code), "I", mapped=True),
            "currier_language": attributed(attributes.get("L"), "L"),
            "hand": attributed(attributes.get("H"), "H"),
            "quire": attributed(attributes.get("Q"), "Q"),
            "image_source": image_source,
            "transcription_source": {
                "source_id": "SRC-004",
                "locator": f"data/raw/ZL3b-n.txt#{folio}",
                "version": TRANSCRIPTION_VERSION,
                "checksum": f"sha256:{TRANSCRIPTION_SHA256}",
            },
            "has_image": None,
            "illustration_class": [],
            "object_types": [],
            "text_region_count": None,
            "label_count": None,
            "running_text_count": None,
            "annotation_status": "unreviewed" if has_transcription else "blocked",
            "uncertainty": {
                "folio_identity": uncertainty(folio_confidence, "IVTFF page locus" + (" plus local render-manifest match." if image else "; authoritative image alignment pending.")),
                "image_source": uncertainty(None, image_basis),
                "transcription_source": uncertainty(0.8 if has_transcription else None, "Checksummed local SRC-004 snapshot; upstream provenance remains pending." if has_transcription else "No IVTFF page entry."),
                "section": uncertainty(0.5 if section_code else None, "Imported from IVTFF $I and conventionally mapped; not independently verified."),
                "currier_language": uncertainty(0.5 if attributes.get("L") else None, "Imported from IVTFF $L; not independently verified."),
                "hand": uncertainty(0.5 if attributes.get("H") else None, "Imported from IVTFF $H; not independently verified."),
                "quire": uncertainty(0.5 if attributes.get("Q") else None, "Imported from IVTFF $Q; not independently verified."),
                "illustration_class": uncertainty(None, "No image class assigned without image review."),
                "object_types": uncertainty(None, "No object review performed."),
                "text_regions": uncertainty(None, "No region annotation performed."),
            },
            "notes": "Full-universe metadata record. Imported labels are analytical source metadata, not manuscript facts. Image presence and image class remain unreviewed.",
        })

    payload = {
        "schema_version": "0.1.0",
        "experiment_id": "EXP-001",
        "generated_date": "2026-07-12",
        "generation_script": "experiments/EXP-001/generate_full_folio_metadata.py",
        "parser_version": PARSER_VERSION,
        "scope": "Union of all folio/page loci in SRC-004 and all folios in the available local image-render manifest.",
        "record_count": len(records),
        "source_counts": {
            "transcription_pages": len(corpus.pages),
            "image_manifest_entries": len(image_entries),
            "union_records": len(folios),
            "transcription_only": len(set(corpus.pages) - set(image_entries)),
            "image_manifest_only": len(set(image_entries) - set(corpus.pages)),
            "both": len(set(corpus.pages) & set(image_entries)),
        },
        "limitations": [
            "Section, Currier language, hand, and quire labels are imported from SRC-004 and are not independently verified.",
            "The local PDF/render derivative chain is unregistered and exact Yale image locators are unverified.",
            "has_image is null and image classes are empty because the full table has not received image review.",
            "Counts describe source metadata coverage only and do not establish language identity, meaning, or illustration identity.",
        ],
        "records": records,
    }
    distributions = {
        "status": "level_1_descriptive_source_metadata_counts",
        "experiment_id": "EXP-001",
        "generated_date": "2026-07-12",
        "record_count": len(records),
        "limitations": payload["limitations"] + ["No significance test or inferential statistic was computed."],
        "tables": {
            "folio_count_by_section": one_way(records, "section"),
            "folio_count_by_currier_language": one_way(records, "currier_language"),
            "folio_count_by_hand": one_way(records, "hand"),
            "section_x_currier_language": cross_tab(records, "section", "currier_language"),
            "hand_x_currier_language": cross_tab(records, "hand", "currier_language"),
            "section_x_hand": cross_tab(records, "section", "hand"),
        },
    }
    return payload, distributions


def main() -> None:
    payload, distributions = build()
    OUTPUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    DISTRIBUTIONS.write_text(json.dumps(distributions, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"records": payload["record_count"], "output": str(OUTPUT), "distributions": str(DISTRIBUTIONS)}))


if __name__ == "__main__":
    main()
