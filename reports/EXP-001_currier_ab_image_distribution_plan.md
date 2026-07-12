# EXP-001: Currier A/B image distribution

Status: proposed; planning only. This experiment asks whether illustrated folios occur under both imported Currier labels and which broad visual/layout attributes they share. It does not assume that A/B are languages, that illustrations encode topics, or that visible forms identify real objects.

## Classification

- Currier A/B or scribal-hand structure; folio acquisition/alignment; illustration/text correlation; source provenance.
- Required data: source-linked folio images, versioned transcription/page metadata, source-attributed Currier/hand/quire/section labels, and independently reviewed image annotations.
- Evidence: validated folio-side records and complete distribution/coverage tables.
- Not enough: selected examples, visual impressions, an unstratified A/B count, or in-sample classification accuracy.

## Questions and preregistered outcomes

1. Among folios with known Currier A or B attribution, what proportion have an illustration under a declared `has_image` rule?
2. Which predeclared broad classes occur in both groups: `plant_like`, `circular_diagram`, `human_figure`, `container_like`, `other`, and `none`?
3. Which non-semantic layout properties are shared: text-region count, label count, running-text count, illustration count, and approximate image/text area?

The first output is descriptive (Level 1 at most). Any replicated association requires controls and claim-gate review.

## Method

1. Freeze image, transcription, Currier, hand, quire, and section sources; record versions and conflicts.
2. Define a folio-side universe before annotation. Record missing, unclassified, and non-running-text pages rather than dropping them.
3. Pilot the schema and CSV on a small stratified set; do not download a large image corpus.
4. Annotate without plant/species names. A second reviewer checks `has_image`, class, counts, and uncertainty.
5. Cross-tabulate Currier label by illustration presence/class and report denominators, missingness, confidence intervals, and effect sizes.
6. Stratify or model by section, hand, quire, folio side, source, and reviewer. Keep complete quires/related folios together in any held-out split.
7. List shared A/B properties only when the same predeclared category occurs in both with adequate reviewed coverage; do not interpret why.

## Controls, falsification, and stop conditions

- Controls: shuffled Currier labels within section; section-only, hand-only, and missingness-only baselines; reviewer/source prediction checks; sensitivity excluding low-confidence records.
- Falsification: an apparent A/B association disappears after section/hand/quire control, depends on one source/reviewer, or fails held-out review.
- Stop if label provenance is unresolved, annotation agreement is inadequate, strata are too sparse, or further variants would be post-hoc tuning.

## Planned outputs

- `experiments/EXP-001/input_manifest.json`
- `experiments/EXP-001/folio_image_metadata.csv`
- `experiments/EXP-001/coverage.csv`
- `experiments/EXP-001/distributions.csv`
- `experiments/EXP-001/controls.json`
- `experiments/EXP-001/limitations.md`

## Package gate

The parser/corpus/analysis core passed a synthetic smoke test on 2026-07-11. Full CLI/MCP verification is blocked in the current environment because `mcp` is absent and installed Typer `0.7.0` is below `requirements.txt` (`mcp[cli]>=1.27,<2`, `typer>=0.16,<1`). Before implementation, install the declared requirements in an isolated environment, add `pyproject.toml` from the audited migration pattern, and run parser, CLI, and MCP-function tests.
