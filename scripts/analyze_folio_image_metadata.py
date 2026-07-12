#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
from pathlib import Path

from voynich_research.folio_image_metadata import (
    analyze_folio_image_metadata,
    load_folio_image_metadata,
    shuffled_labels_within_section,
    validate_folio_image_metadata,
)


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("Usage: python scripts/analyze_folio_image_metadata.py INPUT OUTPUT CONTROLS", file=sys.stderr)
        return 2
    source, output, controls_output = map(Path, argv)
    validation = validate_folio_image_metadata(source)
    if not validation["valid"]:
        print(json.dumps(validation, indent=2), file=sys.stderr)
        return 1
    records = load_folio_image_metadata(source)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(analyze_folio_image_metadata(records), indent=2) + "\n", encoding="utf-8")
    controls_output.write_text(json.dumps(shuffled_labels_within_section(records), indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"valid": True, "records": len(records), "output": str(output), "controls": str(controls_output)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
