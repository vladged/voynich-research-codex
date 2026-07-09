from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class PageMetadata:
    folio: str
    attributes: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class VoynichLine:
    locus: str
    folio: str
    line_number: str
    rendition: str
    raw_body: str
    tokens: tuple[str, ...]

    @property
    def basic_tokens(self) -> tuple[str, ...]:
        return tuple(token for token in self.tokens if token.isascii() and token.isalpha())
