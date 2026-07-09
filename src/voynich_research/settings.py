from __future__ import annotations

import os
from pathlib import Path


def corpus_path(override: str | Path | None = None) -> Path:
    candidate = override or os.getenv("VOYNICH_IVTFF_PATH", "data/raw/ZL3b-n.txt")
    return Path(candidate).expanduser()
