#!/usr/bin/env python3
"""Basic token/glyph statistics for a plain-text transcription.

This script assumes whitespace-separated tokens and simple character iteration.
It is a baseline utility only. Real experiments must record transcription and
normalization details.
"""
from __future__ import annotations
from collections import Counter
from pathlib import Path
import json
import sys

def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("Usage: python scripts/basic_text_stats.py input.txt output.json", file=sys.stderr)
        return 2
    text = Path(argv[0]).read_text(encoding="utf-8")
    tokens = [t for t in text.split() if t]
    glyphs = [ch for ch in text if not ch.isspace()]
    out = {
        "input": argv[0],
        "token_count": len(tokens),
        "type_count": len(set(tokens)),
        "glyph_count": len(glyphs),
        "glyph_types": len(set(glyphs)),
        "top_tokens": Counter(tokens).most_common(50),
        "top_glyphs": Counter(glyphs).most_common(50)
    }
    Path(argv[1]).write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {argv[1]}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
