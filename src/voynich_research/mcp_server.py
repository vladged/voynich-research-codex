from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from .analysis import (
    conditional_glyph_entropy,
    find_occurrences,
    glyph_entropy,
    glyph_frequencies,
    word_frequencies,
)
from .analysis import (
    token_neighbors as analyze_neighbors,
)
from .corpus import Corpus
from .settings import corpus_path

mcp = FastMCP("Voynich Lab", json_response=True)


@lru_cache(maxsize=4)
def _load_cached(path_text: str) -> Corpus:
    return Corpus.from_path(Path(path_text))


def _corpus() -> Corpus:
    path = corpus_path().resolve()
    return _load_cached(str(path))


@mcp.tool()
def corpus_summary() -> dict[str, object]:
    """Return corpus size, token counts, and available IVTFF metadata keys."""
    return _corpus().summary()


@mcp.tool()
def top_words(
    limit: int = 25,
    folio: str | None = None,
    metadata_key: str | None = None,
    metadata_value: str | None = None,
) -> dict[str, object]:
    """Count Basic EVA word forms, optionally filtered by folio or one page metadata value."""
    if not 1 <= limit <= 1000:
        raise ValueError("limit must be between 1 and 1000")
    metadata = (
        {metadata_key: metadata_value}
        if metadata_key is not None and metadata_value is not None
        else None
    )
    corpus = _corpus()
    lines = corpus.select(folio=folio, metadata=metadata)
    return {
        "filters": {
            "folio": folio,
            "metadata": metadata,
        },
        "frequencies": word_frequencies(lines, limit=limit),
    }


@mcp.tool()
def top_glyphs(
    limit: int = 25,
    folio: str | None = None,
) -> dict[str, object]:
    """Count Basic EVA glyph characters."""
    if not 1 <= limit <= 1000:
        raise ValueError("limit must be between 1 and 1000")
    corpus = _corpus()
    return {
        "folio": folio,
        "frequencies": glyph_frequencies(
            corpus.select(folio=folio),
            limit=limit,
        ),
    }


@mcp.tool()
def find_token(token: str, limit: int = 100) -> dict[str, object]:
    """Find exact normalized token occurrences with locus and line context."""
    if not 1 <= limit <= 10000:
        raise ValueError("limit must be between 1 and 10000")
    matches = find_occurrences(_corpus().lines, token, limit=limit)
    return {
        "token": token,
        "returned": len(matches),
        "occurrences": matches,
    }


@mcp.tool()
def token_neighbors(
    token: str,
    window: int = 1,
    limit: int = 25,
) -> dict[str, object]:
    """Count Basic EVA tokens appearing near an exact token on the same line."""
    if not 1 <= window <= 10:
        raise ValueError("window must be between 1 and 10")
    if not 1 <= limit <= 1000:
        raise ValueError("limit must be between 1 and 1000")
    return {
        "token": token,
        "window": window,
        **analyze_neighbors(
            _corpus().lines,
            token,
            window=window,
            limit=limit,
        ),
    }


@mcp.tool()
def folio_text(folio: str) -> dict[str, object]:
    """Return normalized tokens, raw IVTFF line bodies, and metadata for one folio."""
    return _corpus().folio_payload(folio)


@mcp.tool()
def entropy_report(folio: str | None = None) -> dict[str, object]:
    """Calculate Basic EVA glyph entropy and next-glyph conditional entropy."""
    corpus = _corpus()
    lines = corpus.select(folio=folio)
    return {
        "folio": folio,
        "glyph_entropy_bits": glyph_entropy(lines),
        "conditional_glyph_entropy_bits": conditional_glyph_entropy(lines),
        "method": "Transitions are counted only within Basic EVA tokens.",
    }


def main() -> None:
    transport = os.getenv("VOYNICH_MCP_TRANSPORT", "stdio")
    if transport not in {"stdio", "streamable-http", "sse"}:
        raise ValueError(
            "VOYNICH_MCP_TRANSPORT must be stdio, streamable-http, or sse"
        )
    mcp.run(transport=transport)


if __name__ == "__main__":
    main()
