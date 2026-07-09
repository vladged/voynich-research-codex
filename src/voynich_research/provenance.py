from __future__ import annotations

import hashlib
import re
from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as distribution_version
from pathlib import Path

from . import __version__
from .ivtff import (
    DEFAULT_ALTERNATIVE_STRATEGY,
    DEFAULT_ENCODING,
    DEFAULT_STRICT,
    PARSER_VERSION,
)

VERSION_RE = re.compile(
    r"^Version\s+(?P<version>.+?)(?:\s+of\s+(?P<date>.+))?$",
    re.IGNORECASE,
)


def voynich_lab_version() -> str:
    try:
        return distribution_version("voynich-lab")
    except PackageNotFoundError:
        return __version__


def _initial_comment_lines(text: str) -> list[str]:
    comments: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped and not comments:
            continue
        if not stripped and comments:
            continue
        if not stripped.startswith("#"):
            break
        comments.append(stripped)
    return comments


def parse_initial_comments(text: str) -> dict[str, str | None]:
    ivtff_format_header: str | None = None
    transcription_name: str | None = None
    transcription_version: str | None = None
    transcription_version_date: str | None = None

    for comment in _initial_comment_lines(text):
        if comment.startswith("#=IVTFF"):
            ivtff_format_header = comment
            continue

        comment_text = comment[1:].strip()
        if not comment_text:
            continue

        version_match = VERSION_RE.match(comment_text)
        if version_match:
            transcription_version = version_match.group("version").strip()
            version_date = version_match.group("date")
            transcription_version_date = version_date.strip() if version_date else None
            continue

        if transcription_name is None:
            transcription_name = comment_text

    return {
        "ivtff_format_header": ivtff_format_header,
        "transcription_name": transcription_name,
        "version": transcription_version,
        "version_date": transcription_version_date,
    }


def line_count(text: str) -> int:
    return len(text.splitlines())


def ivtff_provenance(
    path: str | Path,
    *,
    alternative_strategy: str = DEFAULT_ALTERNATIVE_STRATEGY,
    strict: bool = DEFAULT_STRICT,
) -> dict[str, object]:
    source_path = Path(path).expanduser().resolve()
    if not source_path.exists():
        raise FileNotFoundError(f"IVTFF file not found: {source_path}")

    source_bytes = source_path.read_bytes()
    text = source_bytes.decode(DEFAULT_ENCODING)
    initial_metadata = parse_initial_comments(text)

    return {
        "absolute_file_path": str(source_path),
        "file_size_bytes": len(source_bytes),
        "line_count": line_count(text),
        "sha256_checksum": hashlib.sha256(source_bytes).hexdigest(),
        **initial_metadata,
        "voynich_lab_version": voynich_lab_version(),
        "parser_version": PARSER_VERSION,
        "parser_settings": {
            "encoding": DEFAULT_ENCODING,
            "alternative_strategy": alternative_strategy,
            "strict": strict,
        },
    }