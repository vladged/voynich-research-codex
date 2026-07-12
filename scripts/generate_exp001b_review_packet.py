#!/usr/bin/env python3
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
INPUT_MANIFEST = ROOT / "experiments/EXP-001B/input_manifest.json"
RENDER_MANIFEST = ROOT / "experiments/EXP-001B/render_manifest.json"
PACKET = ROOT / "experiments/EXP-001B/review_packet"

BLINDED_COLUMNS = (
    "folio", "side", "image_locator", "review_id", "reviewer", "review_status",
    "illustration_class", "object_types", "text_region_count", "label_count",
    "running_text_count", "folio_identity_confidence", "image_source_confidence",
    "illustration_class_confidence", "object_types_confidence",
    "text_regions_confidence", "problems", "notes",
)


def stable_order(records: list[dict]) -> list[dict]:
    return sorted(records, key=lambda row: (hashlib.sha256(f"EXP-001B-BLIND|{row['folio']}|{row['side']}".encode()).hexdigest(), row["folio"]))


def contact_sheet(records: list[dict], output: Path, *, columns: int = 3) -> None:
    thumb_width, thumb_height, label_height, gap = 306, 396, 32, 12
    rows = (len(records) + columns - 1) // columns
    canvas = Image.new("RGB", (columns * (thumb_width + gap) + gap, rows * (thumb_height + label_height + gap) + gap), "white")
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=20)
    for index, record in enumerate(records):
        x = gap + (index % columns) * (thumb_width + gap)
        y = gap + (index // columns) * (thumb_height + label_height + gap)
        with Image.open(ROOT / record["image_locator"]) as source:
            image = source.convert("RGB")
            image.thumbnail((thumb_width, thumb_height), Image.Resampling.LANCZOS)
            paste_x = x + (thumb_width - image.width) // 2
            paste_y = y + label_height + (thumb_height - image.height) // 2
            canvas.paste(image, (paste_x, paste_y))
        draw.text((x, y), record["review_id"], fill="black", font=font)
    canvas.save(output, format="PNG", optimize=False)


def main() -> None:
    inputs = json.loads(INPUT_MANIFEST.read_text(encoding="utf-8"))
    renders = json.loads(RENDER_MANIFEST.read_text(encoding="utf-8"))
    render_by_key = {(row["folio"], row["side"]): row for row in renders["entries"]}
    ordered = stable_order(inputs["selected_records"])
    PACKET.mkdir(parents=True, exist_ok=True)
    packet_rows: list[dict] = []
    private_rows: list[dict] = []
    for index, source in enumerate(ordered, start=1):
        review_id = f"R{index:03d}"
        render = render_by_key[(source["folio"], source["side"])]
        packet_rows.append({
            "folio": source["folio"], "side": source["side"],
            "image_locator": source["image_locator"], "review_id": review_id,
            "reviewer": "", "review_status": "queued", "illustration_class": "",
            "object_types": "", "text_region_count": "", "label_count": "",
            "running_text_count": "", "folio_identity_confidence": "",
            "image_source_confidence": "", "illustration_class_confidence": "",
            "object_types_confidence": "", "text_regions_confidence": "",
            "problems": "Exact image must be inspected before annotation", "notes": "",
        })
        private_rows.append({
            "review_id": review_id, "folio": source["folio"], "side": source["side"],
            "image_locator": source["image_locator"], "image_sha256": render["sha256"],
            "pdf_page_index": source["pdf_page_index"], "source_id": renders["source"]["source_id"],
            "section": source["section"], "currier_language": source["currier_language"],
            "hand": source["hand"], "quire": source["quire"], "role": source["role"],
            "metadata_status": "Imported from SRC-004; not independently verified; withheld from reviewer packet.",
        })

    with (PACKET / "blinded_review.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=BLINDED_COLUMNS)
        writer.writeheader()
        writer.writerows(packet_rows)
    mapping = {
        "schema_version": "0.1.0", "experiment_id": "EXP-001B",
        "privacy_note": "Keep this file from reviewers until annotation is locked. Imported metadata is sampling metadata only.",
        "blinding_order_rule": "SHA-256 rank of EXP-001B-BLIND|folio|side, assigned R001 through R026.",
        "records": private_rows,
    }
    (PACKET / "private_review_mapping.json").write_text(json.dumps(mapping, indent=2) + "\n", encoding="utf-8")
    by_id = {row["review_id"]: row for row in packet_rows}
    herbal_ids = {row["review_id"] for row in private_rows if row["section"] == "herbal" and row["role"] == "comparison"}
    herbal = [by_id[row["review_id"]] for row in private_rows if row["review_id"] in herbal_ids]
    remaining = [by_id[row["review_id"]] for row in private_rows if row["review_id"] not in herbal_ids]
    contact_sheet(herbal, PACKET / "contact_sheet_herbal_12.png")
    contact_sheet(remaining, PACKET / "contact_sheet_remaining_14.png")
    print(json.dumps({"rows": len(packet_rows), "herbal_sheet": len(herbal), "remaining_sheet": len(remaining), "packet": str(PACKET)}))


if __name__ == "__main__":
    main()
