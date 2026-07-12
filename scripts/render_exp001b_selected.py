#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import pymupdf


PDF_SHA256 = "b90d18f2ea08427e1a6fb10b0eec571786e2e44914c5be8cb9f93efec9f14abc"
SCALE = 2.0
ALPHA = False
COLORSPACE = "DeviceRGB"
OUTPUT_RULE = "{folio}.png"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def render_selected(pdf_path: Path, input_manifest: Path, output_dir: Path) -> dict[str, Any]:
    actual_pdf_hash = sha256(pdf_path)
    if actual_pdf_hash != PDF_SHA256:
        raise RuntimeError(f"PDF checksum mismatch: {actual_pdf_hash}")
    selection = json.loads(input_manifest.read_text(encoding="utf-8"))["selected_records"]
    if not selection:
        raise RuntimeError("selection is empty")
    output_dir.mkdir(parents=True, exist_ok=True)
    document = pymupdf.open(pdf_path)
    entries: list[dict[str, Any]] = []
    try:
        for record in selection:
            page_index = int(record["pdf_page_index"])
            if not 0 <= page_index < document.page_count:
                raise RuntimeError(f"page index out of range for {record['folio']}: {page_index}")
            filename = OUTPUT_RULE.format(folio=record["folio"])
            output = output_dir / filename
            pixmap = document[page_index].get_pixmap(
                matrix=pymupdf.Matrix(SCALE, SCALE),
                colorspace=pymupdf.csRGB,
                alpha=ALPHA,
            )
            pixmap.save(output)
            entries.append({
                "folio": record["folio"],
                "side": record["side"],
                "pdf_page_index": page_index,
                "output_filename": filename,
                "width_px": pixmap.width,
                "height_px": pixmap.height,
                "sha256": sha256(output),
            })
    finally:
        document.close()
    return {
        "pymupdf_version": pymupdf.VersionBind,
        "pdf_sha256": actual_pdf_hash,
        "scale": SCALE,
        "alpha": ALPHA,
        "colorspace": COLORSPACE,
        "output_filename_rule": OUTPUT_RULE,
        "entries": entries,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Render only the folios selected for EXP-001B.")
    parser.add_argument("--pdf", type=Path, default=Path("data/raw/Voinich_Manuscript.pdf"))
    parser.add_argument("--input-manifest", type=Path, default=Path("experiments/EXP-001B/input_manifest.json"))
    parser.add_argument("--output-dir", type=Path, required=True, help="Explicit output directory; no whole-manuscript mode exists.")
    parser.add_argument("--write-run-manifest", type=Path, help="Optional JSON record for this rendering run.")
    args = parser.parse_args()
    result = render_selected(args.pdf, args.input_manifest, args.output_dir)
    if args.write_run_manifest:
        args.write_run_manifest.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"rendered": len(result["entries"]), "output_dir": str(args.output_dir), "pymupdf_version": result["pymupdf_version"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
