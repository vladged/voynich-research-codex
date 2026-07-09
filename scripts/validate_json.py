#!/usr/bin/env python3
"""Validate that JSON files parse.

This is intentionally dependency-free. It does not enforce JSON Schema unless you add jsonschema.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

def main(paths: list[str]) -> int:
    if not paths:
        paths = [str(p) for p in Path(".").rglob("*.json") if ".git" not in p.parts]
    ok = True
    for raw in paths:
        path = Path(raw)
        try:
            json.loads(path.read_text(encoding="utf-8"))
            print(f"OK {path}")
        except Exception as exc:
            ok = False
            print(f"FAIL {path}: {exc}", file=sys.stderr)
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
