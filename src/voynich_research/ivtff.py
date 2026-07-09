from __future__ import annotations

import re
from collections.abc import Iterable
from pathlib import Path

from .models import PageMetadata, VoynichLine

PAGE_RE = re.compile(
    r"^<(?P<folio>[^.,>]+)>\s*(?:<!\s*(?P<meta>.*?)>)?\s*$"
)
LINE_RE = re.compile(
    r"^<(?P<locus>[^,>]+),(?P<rendition>[^>]+)>\s*(?P<body>.*)$"
)
META_RE = re.compile(r"\$(?P<key>[A-Za-z])=(?P<value>[^\s>]+)")
ALTERNATIVE_RE = re.compile(r"\[([^:\[\]]*):([^\[\]]*)\]")
LIGATURE_RE = re.compile(r"\{([^{}]*)\}")
INLINE_COMMENT_RE = re.compile(r"<!.*?>")
ANGLE_MARKUP_RE = re.compile(r"<[^>]*>")
HIGH_ASCII_RE = re.compile(r"@\d+;")
DEFAULT_ALTERNATIVE_STRATEGY = "first"
DEFAULT_STRICT = False
DEFAULT_ENCODING = "utf-8-sig"
PARSER_VERSION = "0.1.0"


class IvtffParseError(ValueError):
    """Raised when strict IVTFF parsing encounters malformed input."""


def _resolve_alternatives(text: str, strategy: str) -> str:
    if strategy not in {"first", "second", "uncertain"}:
        raise ValueError("alternative_strategy must be first, second, or uncertain")

    def replacement(match: re.Match[str]) -> str:
        first, second = match.group(1), match.group(2)
        if strategy == "first":
            return first
        if strategy == "second":
            return second
        return "?"

    previous = None
    while previous != text:
        previous = text
        text = ALTERNATIVE_RE.sub(replacement, text)
    return text


def tokenize_body(
    body: str,
    *,
    alternative_strategy: str = DEFAULT_ALTERNATIVE_STRATEGY,
) -> tuple[str, ...]:
    """Normalize one IVTFF text line into conservative EVA-like tokens.

    The original body is retained separately on VoynichLine. This function is
    intentionally conservative and excludes no tokens by itself. Consumers can
    use VoynichLine.basic_tokens for Basic EVA-only analysis.
    """
    text = INLINE_COMMENT_RE.sub("", body)
    text = text.replace("<->", ".")
    text = _resolve_alternatives(text, alternative_strategy)
    text = LIGATURE_RE.sub(r"\1", text)
    text = HIGH_ASCII_RE.sub("?", text)
    text = ANGLE_MARKUP_RE.sub("", text)
    text = text.replace("'", "")

    parts = re.split(r"[\s.,]+", text)
    tokens: list[str] = []
    for part in parts:
        token = part.strip("[]{}():;")
        if token:
            tokens.append(token)
    return tuple(tokens)


def parse_ivtff_lines(
    lines: Iterable[str],
    *,
    alternative_strategy: str = DEFAULT_ALTERNATIVE_STRATEGY,
    strict: bool = DEFAULT_STRICT,
) -> tuple[list[VoynichLine], dict[str, PageMetadata]]:
    parsed_lines: list[VoynichLine] = []
    pages: dict[str, PageMetadata] = {}
    current_folio: str | None = None

    for source_line_number, source_line in enumerate(lines, start=1):
        line = source_line.rstrip("\r\n")
        stripped = line.strip()

        if not stripped or stripped.startswith("#"):
            continue

        page_match = PAGE_RE.match(stripped)
        if page_match:
            current_folio = page_match.group("folio")
            metadata_text = page_match.group("meta") or ""
            attributes = {
                match.group("key"): match.group("value")
                for match in META_RE.finditer(metadata_text)
            }
            pages[current_folio] = PageMetadata(current_folio, attributes)
            continue

        line_match = LINE_RE.match(stripped)
        if line_match:
            locus = line_match.group("locus")
            folio, separator, line_number = locus.rpartition(".")
            if not separator:
                folio = current_folio or ""
                line_number = ""
            if current_folio and folio and folio != current_folio and strict:
                raise IvtffParseError(
                    f"Line {source_line_number}: locus {locus!r} is under folio "
                    f"{current_folio!r}"
                )
            effective_folio = folio or current_folio
            if not effective_folio:
                if strict:
                    raise IvtffParseError(
                        f"Line {source_line_number}: text line has no folio context"
                    )
                effective_folio = "unknown"

            body = line_match.group("body")
            parsed_lines.append(
                VoynichLine(
                    locus=locus,
                    folio=effective_folio,
                    line_number=line_number,
                    rendition=line_match.group("rendition"),
                    raw_body=body,
                    tokens=tokenize_body(
                        body,
                        alternative_strategy=alternative_strategy,
                    ),
                )
            )
            continue

        if strict:
            raise IvtffParseError(
                f"Line {source_line_number}: unsupported IVTFF syntax: {stripped!r}"
            )

    return parsed_lines, pages


def parse_ivtff(
    path: str | Path,
    *,
    alternative_strategy: str = DEFAULT_ALTERNATIVE_STRATEGY,
    strict: bool = DEFAULT_STRICT,
) -> tuple[list[VoynichLine], dict[str, PageMetadata]]:
    corpus_path = Path(path)
    if not corpus_path.exists():
        raise FileNotFoundError(f"IVTFF file not found: {corpus_path}")
    with corpus_path.open("r", encoding=DEFAULT_ENCODING) as handle:
        return parse_ivtff_lines(
            handle,
            alternative_strategy=alternative_strategy,
            strict=strict,
        )
