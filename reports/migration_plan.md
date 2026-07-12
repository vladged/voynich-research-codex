# Migration plan: `voynich-lab-starter` capabilities

Status: planning and file-level recommendations only (updated 2026-07-11).

## Scope and inspection result

The requested sibling `../voynich-lab-starter` is not available, but the upstream repository was inspected read-only at [GitHub](https://github.com/vladged/voynich-lab-starter), pinned to commit `a75d45fe10615f0da447b1099f1b4b3c8a7e8c1b` (repository HEAD when inspected). It is MIT licensed, copyright 2026 Vlad Gedgafov.

This repository already contains the upstream implementations from `src/voynich_lab/` under `src/voynich_research/`: `ivtff.py`, `models.py`, `corpus.py`, `analysis.py`, `cli.py`, `mcp_server.py`, `visual_annotations.py`, YAML/provenance helpers, and crib/candidate scoring modules. Direct no-index comparisons of representative core modules (`analysis.py`, `corpus.py`, `ivtff.py`, and `visual_annotations.py`) found no content differences; initial hash differences were caused by line endings. This is therefore primarily an audit, packaging, testing, and policy-isolation task—not a source-code port.

The upstream contains `pyproject.toml`, `uv.lock`, and seven test modules, while this repository has no discovered packaging configuration or tests. Upstream runtime dependencies are `mcp[cli]>=1.27,<2`, `PyYAML>=6,<7`, and `typer>=0.16,<1`; its development group contains pytest, Ruff, and mypy. `requirements.txt` here lists numerical/research packages and `jsonschema` but omits those imported runtime packages. Existing untracked raw/derived data must not be moved, modified, or used as evidence until registered with provenance; no new images should be downloaded during migration.

## Upstream reuse decision

Safe to adapt after renaming imports/package metadata:

- `pyproject.toml` build configuration, console-entry-point pattern, pytest configuration, Ruff configuration, and dependency bounds. Change the distribution/package names to `voynich-research` / `voynich_research`; merge rather than discard this repository's declared analysis dependencies.
- `uv.lock` only after the target `pyproject.toml` is finalized; regenerate it for the target rather than copying it as authoritative.
- `tests/test_ivtff.py`: useful small synthetic fixtures for page metadata, alternatives, markup removal, uncertain tokens, and tokenization. Expand it with strict-mode failures and every supported alternative strategy.
- `tests/test_provenance.py`: useful checksum, source-header, parser-setting, and CLI JSON tests. Rename the package/version expectations and add source-registry linkage.
- `tests/test_analysis.py`: useful deterministic frequency, occurrence, neighbor, entropy, and invalid-window checks. Rename “word” assertions/output to “token” where the public API changes.
- The non-semantic portions of `tests/test_visual_annotations.py`: retain geometry ordering, cross-folio locus, and dangling-reference failures. Replace `leaf`/`plant` types with broad neutral types such as `plant_like_form` or `illustration_component`, and extend fixtures to the proposed source/uncertainty schema.
- The visual-validation CLI assertion in `tests/test_crib_cli.py`, moved to a dedicated non-semantic CLI test.

Do not bring into the accepted research path:

- `tests/test_crib_evaluation.py`, because it asserts that an interpretation labelled `leaf` should outscore another candidate based on a leaf annotation. This encodes the semantic shortcut prohibited by project policy.
- The crib evaluation/score assertion in `tests/test_crib_cli.py`.
- `tests/test_cribs.py` unchanged, because its schema centers `candidate_meanings` and semantic visual relations. It may be retained only as a historical compatibility test inside an explicitly quarantined candidate-evidence package, then rewritten around `candidate_interpretations` and non-promotional evidence reporting.
- `docs/SCORING.md` and `docs/CRIBS.md` as normative documentation. Archive them with the pinned revision or rewrite them under the candidate-evidence policy. `docs/ROADMAP.md` should be mined selectively; its semantic/RAG/multimodal phases do not override this repository's claim gates.

## Research classification

- Classification: source provenance; folio acquisition/alignment; transcription normalization; tokenization; illustration/text correlation; Currier A/B structure; mixed workflow.
- Evidence: versioned IVTFF fixtures, source-registered image references, explicit metadata attribution, deterministic parser outputs, and validator/test results.
- Controls: malformed and ambiguous IVTFF fixtures, alternate tokenization strategies, missing/conflicting folio mappings, shuffled Currier labels, and annotations with invalid geometry or cross-folio loci.
- Falsification: failure to reproduce expected fixtures, irreversible normalization, source-unattributed labels, leakage from Currier labels into feature selection, or validation that permits semantic identifications as observations.
- Not enough: a successful import, plausible token counts, visual resemblance, an in-sample A/B split, or a high candidate score.

## Proposed target layout and sequence

1. **Freeze the inspected source.** Register repository URL and commit `a75d45fe10615f0da447b1099f1b4b3c8a7e8c1b`, record the MIT license, and optionally checksum a source archive if one is retained. No further code copy is required for the existing modules.
2. **Add packaging and test foundations.** Add `pyproject.toml` with runtime dependencies (`typer`, `PyYAML`, `mcp`) and optional analysis dependencies. Add `tests/fixtures/ivtff/`, `tests/fixtures/annotations/`, and unit/integration test directories. Do not point default tests at unregistered `data/raw` files.
3. **Port the data contract first.** Keep `PageMetadata` and `VoynichLine`, but document that tokens and page attributes are transcription-derived. Add folio metadata models corresponding to `schemas/folio_image_text_metadata.schema.json`; retain source IDs and per-field uncertainty.
4. **Port IVTFF parsing.** Audit `ivtff.py` against the frozen old source and the IVTFF specification/version used by the transcription. Preserve raw bodies; expose explicit strictness and alternative-reading policy; test comments, page tags, loci, uncertain glyphs, alternatives, malformed input, BOM handling, and reversibility/loss notes.
5. **Port `Corpus`.** Keep immutable line/page collections and explicit selectors. Add source/provenance metadata to construction and output. Reject or report unknown metadata keys rather than silently conflating missing values. Test folio selection, metadata selection, summary, and folio payload.
6. **Port descriptive analyses.** Move frequency, occurrence, neighbor, and entropy functions only after tokenization is declared. Prefer “token” over “word” in public names/output. Add empty-input, boundary, generator/iterator, and known-fixture tests. Currier analyses must isolate labels from feature selection and reserve held-out folios.
7. **Port CLI pattern.** Retain thin Typer commands that call tested library functions and emit deterministic JSON. Rename `top-words` to `top-tokens` (optionally retain a deprecated alias). Add explicit source/version/normalization information to every output. Add `metadata validate` and image/text alignment validation commands.
8. **Port MCP pattern.** Keep the MCP server as a thin read-only adapter. Make corpus/source paths explicit configuration, include provenance in responses, bound output sizes, and test tool functions without starting a transport. Do not expose candidate ranking as a meaning/translation tool.
9. **Port visual annotation validation.** Reconcile `visual_annotations.py` with the proposed JSON Schema. Require image and transcription source references, side, attributed Currier/hand/quire/section values, separate uncertainty, unique IDs, normalized ordered boxes, valid object references, and folio-local loci. Broad descriptive object classes are allowed; plant species identifications are not.
10. **Run migration parity and policy review.** Compare old/new outputs on small committed fixtures, document intentional differences, run the claim gate, and record failures. Only then mark components migrated.

## Semantic scoring isolation

The current `cribs.py`, `constraints.py`, and `scoring.py` encode `candidate_meanings`, direct visual-object support, and ranked `support_score` output. These are not acceptable meaning logic and must not feed claims, corpus metadata, annotations, or the claim gate.

Recommended quarantine:

- Rename the workflow from `crib` to `candidate-evidence`.
- Rename `candidate_meanings` to `candidate_interpretations`, `meaning` to `interpretation_label`, and `support_score` to `heuristic_evidence_score`.
- Move modules under `src/voynich_research/candidate_evidence/` and outputs under `experiments/candidate_evidence/`; mark every output `exploratory_only: true`, `semantic_status: unvalidated`, and `claim_level: 4_candidate_hypothesis`.
- Replace “visual context support” with neutral co-occurrence reporting. Never award semantic support because an interpretation label equals a human object label.
- Report factor values, missingness, contradictory observations, corpus coverage, preprocessing, and baselines without declaring a winner. If ranking remains for queue triage, label it non-probabilistic and prohibit promotion to accepted meaning.
- Remove the crib commands from the default CLI/MCP surface until renamed, tested, and policy-gated. Preserve historical behavior only behind an explicitly experimental namespace for reproducibility.

## File-level recommendations

| Current file | Recommendation |
|---|---|
| `src/voynich_research/ivtff.py` | Audit and fixture-test; preserve with explicit normalization contract. |
| `models.py`, `corpus.py` | Add provenance and folio metadata types; keep transcription facts distinct from manuscript facts. |
| `analysis.py` | Port descriptive functions; rename word terminology and attach method metadata. |
| `cli.py` | Keep thin adapter; add provenance/alignment commands; quarantine crib namespace. |
| `mcp_server.py` | Keep read-only bounded tools; add provenance; omit semantic ranking tools. |
| `visual_annotations.py` | Align with proposed schema and per-field uncertainty; enforce geometry/reference integrity. |
| `cribs.py`, `constraints.py`, `scoring.py` | Isolate and rename as candidate evidence reporting; remove meaning-support inference. |
| `requirements.txt` | Replace or supplement with packaged dependency groups. |
| `schemas/folio_image_text_metadata.schema.json` | Review as the proposed contract; add controlled vocabularies only after source audit. |
| `tests/` | Create parser, corpus, analysis, CLI, MCP-function, schema, and annotation-validator suites. |

## Stop condition

Planning stops here. Implementation can reopen with the pinned upstream revision as the migration source, beginning with packaging and the four safe test groups above. Nothing in the current code, upstream tests, or local data supports a semantic claim or plant identification.
