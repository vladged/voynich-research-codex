# Voynich Research Codex

A reproducible, evidence-driven research framework for the Voynich manuscript.

This project is adapted from the investigation discipline of `bellingcat-osint-codex`, but it is **not** an OSINT challenge repo. The Voynich manuscript has no answer box, no known solution, and no single final validation event. The goal is to build falsifiable hypotheses, run controlled experiments, and prevent overclaiming.

## Mission

Study Beinecke MS 408, commonly known as the Voynich manuscript, through documented observations, reproducible experiments, source provenance, and claim validation.

The project is designed to answer questions like:

- Which transcription is being used, and what choices does it encode?
- Do glyph, token, line, folio, quire, or section patterns survive controls?
- Does a proposed hypothesis predict unseen data?
- Does a proposed mapping explain held-out text better than baselines?
- Which hypotheses are falsified, suspended, or still active?

The project is **not** designed to reward attractive decipherment claims without predictive tests.

## Core rule

Do not try to “solve Voynich” first.

Build a research system that makes bad hypotheses fail quickly and records why they failed.

## How this differs from the Bellingcat project

| Bellingcat challenge framework | Voynich research framework |
|---|---|
| One bounded puzzle | Long-running research program |
| Answer submission | Claim validation |
| `submission_gate` | `claim_gate` |
| Attempts and rejections | Experiments, baselines, falsification |
| Search/source discovery | Source provenance + corpus construction |
| Answer string validation | Reproducible mapping / predictive validation |
| Human-review stop | Pause pending new evidence or better method |

## Project layout

```text
voynich-research-codex/
  AGENTS.md
  README.md
  policy.json
  data/
    raw/
      yale_ms408/
      multispectral/
    transcriptions/
      eva/
      other/
    metadata/
      source_registry.json
  folios/
    _template/
      observations/
      crops/
      experiments/
      reports/
  hypotheses/
  claim_validations/
  experiments/
    _template/
    glyph_inventory/
    word_position/
    currier_ab/
    topic_clustering/
    cipher_generators/
  reports/
    initial_research_plan.md
  sources/
    source_registry.md
  scripts/
    init_folio.py
    validate_json.py
    claim_gate.py
    basic_text_stats.py
  schemas/
  prompts/
  notebooks/
```

## Recommended first workflow

1. Read `AGENTS.md`.
2. Run an acquisition/provenance pass for Yale Beinecke MS 408.
3. Register every data source in `data/metadata/source_registry.json`.
4. Choose one narrow first experiment, not a grand decipherment.
5. Record direct observations before inference.
6. Record hypotheses with falsification tests.
7. Run baselines and controls.
8. Validate claims with `scripts/claim_gate.py`.

## Suggested first experiments

### Experiment 1: folio acquisition and transcription alignment

Goal: prove that image folios and transcription folios align correctly before any analysis.

Outputs:

- folio registry
- image/transcription alignment table
- missing folios or uncertain foliation notes
- source provenance report

### Experiment 2: glyph inventory baseline

Goal: build a stable glyph/token inventory from one transcription, then compare it against another transcription.

Outputs:

- glyph counts
- token counts
- rare glyph table
- transcription disagreement table
- no linguistic claims

### Experiment 3: line-position effects

Goal: test whether glyphs or tokens behave differently at line start, line end, paragraph start, or label text.

Outputs:

- positional frequency tables
- effect-size estimates
- shuffled controls
- section/folio stratification

### Experiment 4: Currier A/B replication

Goal: reproduce the broad Currier A/B distinction using transparent features and held-out tests.

Outputs:

- feature table
- classifier or clustering result
- held-out evaluation
- uncertainty by folio
- comparison with established labels

## Claim levels

The project distinguishes five claim levels:

```text
0 = raw observation
1 = descriptive pattern
2 = replicated pattern with controls
3 = predictive model on held-out data
4 = interpretive hypothesis
5 = decipherment or semantic claim
```

Level 5 claims require the strictest evidence and are blocked by default unless `policy.json` allows them and the claim gate passes.

## Do not do this

- Do not accept a translation because it sounds plausible.
- Do not identify a plant because it visually resembles a modern species.
- Do not claim a glyph is a letter without predictive tests.
- Do not claim a language family from a few word similarities.
- Do not treat statistical similarity as semantic proof.
- Do not tune a method on the whole manuscript and then call the same data “validation.”
- Do not hide failed experiments.

## Initial Codex prompt

Use this to start the project inside Codex:

```text
Use this repository as a Voynich manuscript research framework.

Do not claim a decipherment.

First run only:
1. Inspect README.md, AGENTS.md, and policy.json.
2. Create or update `sources/source_registry.md` and `data/metadata/source_registry.json` with authoritative source leads for:
   - Yale/Beinecke MS 408 catalog and images
   - transcription sources
   - relevant peer-reviewed computational papers
3. Create `reports/acquisition_plan.md`.
4. Create `reports/first_experiment_plan.md` proposing one narrow, falsifiable experiment.
5. Do not download large image sets yet.
6. Do not run decipherment attempts.
7. Stop after planning and source registry.
```

## Status

Starter scaffold only. No data has been downloaded and no research claim has been validated.
