#!/usr/bin/env python3
"""Create a folio workspace.

Usage:
  python scripts/init_folio.py f001r
"""
from __future__ import annotations
import json
import sys
from pathlib import Path
from datetime import datetime, timezone

def main(argv: list[str]) -> int:
    if not argv:
        print("Usage: python scripts/init_folio.py f001r", file=sys.stderr)
        return 2
    folio = argv[0]
    root = Path("folios") / folio
    for sub in ["crops", "observations", "experiments", "reports"]:
        (root / sub).mkdir(parents=True, exist_ok=True)
    meta = {
        "folio": folio,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "image_sources": [],
        "transcription_sources": [],
        "section_labels": [],
        "currier_labels": [],
        "notes": ""
    }
    (root / "folio.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    (root / "observations" / "observations.json").write_text(json.dumps({"observations": []}, indent=2), encoding="utf-8")
    (root / "reports" / "report.md").write_text(f"# {folio}\n\nNo analysis yet.\n", encoding="utf-8")
    print(f"Created {root}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
