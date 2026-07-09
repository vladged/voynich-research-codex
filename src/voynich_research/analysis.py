from __future__ import annotations

import math
from collections import Counter
from collections.abc import Iterable, Sequence

from .models import VoynichLine


def basic_tokens(lines: Iterable[VoynichLine]) -> list[str]:
    return [token for line in lines for token in line.basic_tokens]


def word_frequencies(
    lines: Iterable[VoynichLine],
    *,
    limit: int | None = None,
) -> list[tuple[str, int]]:
    frequencies = Counter(basic_tokens(lines))
    return frequencies.most_common(limit)


def glyph_frequencies(
    lines: Iterable[VoynichLine],
    *,
    limit: int | None = None,
) -> list[tuple[str, int]]:
    frequencies = Counter(
        glyph
        for token in basic_tokens(lines)
        for glyph in token
    )
    return frequencies.most_common(limit)


def shannon_entropy(symbols: Sequence[str]) -> float:
    if not symbols:
        return 0.0
    counts = Counter(symbols)
    total = len(symbols)
    return -sum(
        (count / total) * math.log2(count / total)
        for count in counts.values()
    )


def glyph_entropy(lines: Iterable[VoynichLine]) -> float:
    glyphs = [
        glyph
        for token in basic_tokens(lines)
        for glyph in token
    ]
    return shannon_entropy(glyphs)


def conditional_glyph_entropy(lines: Iterable[VoynichLine]) -> float:
    """Return H(next glyph | current glyph), within token boundaries."""
    transitions: Counter[tuple[str, str]] = Counter()
    current_counts: Counter[str] = Counter()

    for token in basic_tokens(lines):
        for current, following in zip(token, token[1:], strict=False):
            transitions[(current, following)] += 1
            current_counts[current] += 1

    total = sum(current_counts.values())
    if total == 0:
        return 0.0

    conditional = 0.0
    grouped: dict[str, Counter[str]] = {}
    for (current, following), count in transitions.items():
        grouped.setdefault(current, Counter())[following] = count

    for current, next_counts in grouped.items():
        current_total = current_counts[current]
        weight = current_total / total
        conditional += weight * shannon_entropy(
            list(next_counts.elements())
        )

    return conditional


def find_occurrences(
    lines: Iterable[VoynichLine],
    token: str,
    *,
    limit: int = 100,
) -> list[dict[str, object]]:
    target = token.lower()
    results: list[dict[str, object]] = []
    for line in lines:
        for position, candidate in enumerate(line.tokens):
            if candidate.lower() == target:
                results.append(
                    {
                        "locus": line.locus,
                        "folio": line.folio,
                        "position": position,
                        "tokens": list(line.tokens),
                        "raw_body": line.raw_body,
                    }
                )
                if len(results) >= limit:
                    return results
    return results


def token_neighbors(
    lines: Iterable[VoynichLine],
    token: str,
    *,
    window: int = 1,
    limit: int = 25,
) -> dict[str, list[tuple[str, int]]]:
    if window < 1:
        raise ValueError("window must be at least 1")

    target = token.lower()
    left: Counter[str] = Counter()
    right: Counter[str] = Counter()

    for line in lines:
        tokens = list(line.basic_tokens)
        for index, candidate in enumerate(tokens):
            if candidate.lower() != target:
                continue
            for distance in range(1, window + 1):
                if index - distance >= 0:
                    left[tokens[index - distance]] += 1
                if index + distance < len(tokens):
                    right[tokens[index + distance]] += 1

    return {
        "left": left.most_common(limit),
        "right": right.most_common(limit),
    }
