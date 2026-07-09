from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

from .analysis import basic_tokens
from .ivtff import parse_ivtff
from .models import PageMetadata, VoynichLine


class Corpus:
    def __init__(
        self,
        lines: list[VoynichLine],
        pages: dict[str, PageMetadata],
        source_path: Path,
    ) -> None:
        self.lines = lines
        self.pages = pages
        self.source_path = source_path

    @classmethod
    def from_path(
        cls,
        path: str | Path,
        *,
        alternative_strategy: str = "first",
        strict: bool = False,
    ) -> Corpus:
        source_path = Path(path).expanduser().resolve()
        lines, pages = parse_ivtff(
            source_path,
            alternative_strategy=alternative_strategy,
            strict=strict,
        )
        return cls(lines, pages, source_path)

    def select(
        self,
        *,
        folio: str | None = None,
        metadata: dict[str, str] | None = None,
    ) -> list[VoynichLine]:
        selected = self.lines
        if folio:
            selected = [line for line in selected if line.folio == folio]
        if metadata:
            allowed_folios = {
                page.folio
                for page in self.pages.values()
                if all(page.attributes.get(key) == value for key, value in metadata.items())
            }
            selected = [line for line in selected if line.folio in allowed_folios]
        return selected

    def summary(self) -> dict[str, object]:
        tokens = basic_tokens(self.lines)
        all_tokens = [token for line in self.lines for token in line.tokens]
        return {
            "source_path": str(self.source_path),
            "folios": len(self.pages),
            "lines": len(self.lines),
            "basic_eva_tokens": len(tokens),
            "basic_eva_types": len(set(tokens)),
            "all_normalized_tokens": len(all_tokens),
            "uncertain_or_extended_tokens": len(all_tokens) - len(tokens),
            "metadata_keys": sorted(
                {
                    key
                    for page in self.pages.values()
                    for key in page.attributes
                }
            ),
        }

    def folio_payload(self, folio: str) -> dict[str, object]:
        lines = self.select(folio=folio)
        page = self.pages.get(folio)
        return {
            "folio": folio,
            "metadata": asdict(page)["attributes"] if page else {},
            "lines": [
                {
                    "locus": line.locus,
                    "rendition": line.rendition,
                    "tokens": list(line.tokens),
                    "raw_body": line.raw_body,
                }
                for line in lines
            ],
        }
