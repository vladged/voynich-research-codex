# Initial Research Plan

## Objective

Build a reproducible, falsifiable research environment for Voynich manuscript analysis.

The first objective is not decipherment. The first objective is data provenance, transcription alignment, and baseline statistics.

## Phase 1: Source provenance

Questions:

1. Which image source will be treated as primary?
2. Which transcription source will be treated as the first analytical corpus?
3. Which metadata labels will be imported, and who created them?
4. Which folios are missing, duplicated, folded, or difficult to align?

Outputs:

- `data/metadata/source_registry.json`
- `reports/acquisition_plan.md`
- source checksums
- folio/image/transcription alignment table

## Phase 2: Baseline corpus construction

Questions:

1. What tokenization rules are used?
2. Which glyphs are rare or uncertain?
3. Which lines are labels vs running text?
4. Which folios/sections are excluded from first-pass analysis?

Outputs:

- glyph inventory
- token inventory
- folio-level summary
- source limitations report

## Phase 3: First experiment

Recommended first experiment: line-position effects.

Why: It is narrow, testable, and avoids semantic claims.

Hypothesis example:

> Some glyph/token patterns differ between line-initial, line-medial, and line-final positions more than expected from shuffled controls.

Required controls:

- line-shuffled control
- token-shuffled control
- section-stratified analysis
- transcription-source sensitivity if a second transcription is available

Do not infer language or meaning from this experiment alone.
