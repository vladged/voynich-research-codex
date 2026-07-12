# EXP-002: Currier A/B image-distribution plan

Status: proposed; depends on successful EXP-001 alignment. No experiment run and no claim validated.

## Classification and question

Classification: Currier A/B or scribal-hand structure, illustration/text correlation, and section clustering.

Question: within source and annotation uncertainty, do broad, non-semantic image-layout features have different observed distributions across imported Currier A/B folio labels after controlling for section, hand, quire, and annotation coverage?

This is a distribution test, not evidence that images explain language, that Currier classes have semantic topics, or that any depicted plant/object is identified.

## Inputs and preregistration

- Validated EXP-001-style folio records with source-linked Currier labels and separate uncertainty.
- Broad features fixed before label comparison: illustration-class category, counts of descriptive object types, count/area of text regions, image/text area ratio, layout-region counts, and missingness indicators.
- Source-attributed section, hand, and quire fields used as confounders/strata, never silently treated as ground truth.
- A frozen analysis script, random seed, exclusion rules, and minimum group-size rule.

Exclude semantic object names and species identifications. Do not derive features after inspecting which ones best separate A and B.

## Method

1. Produce a coverage/missingness table by Currier label, section, hand, quire, image source, and annotation reviewer.
2. Compare predeclared categorical distributions with effect sizes and uncertainty intervals; compare continuous layout features with robust effect sizes.
3. Use stratified/permutation tests that preserve major confounder groupings where sample size permits.
4. Fit an explicitly exploratory model on a development split, then evaluate once on held-out folios grouped to avoid leakage across related folios/quires.
5. Repeat sensitivity analyses after excluding low-confidence labels and after varying only predeclared annotation thresholds.
6. Report every feature tested, null result, correction for multiple comparisons, and folios driving large effects.

## Controls and baselines

- Shuffle Currier labels within section (and, where feasible, hand/quire strata).
- Predict the majority class and section-only/hand-only baselines before image features.
- Reviewer/source control: test whether annotation reviewer or image source predicts labels.
- Missingness baseline: test missingness-only features to detect acquisition bias.
- Hold out complete folio/quire groups; do not split regions from the same folio across train and test.

## Success, falsification, and stop conditions

Success for a Level 1 result: a complete descriptive distribution with uncertainty and no semantic interpretation. Level 2 consideration additionally requires a predeclared effect to survive shuffled/stratified controls, multiple-testing correction, source/reviewer sensitivity, and replication under the held-out design.

Falsification: effects disappear under section/hand/quire controls, are driven by missingness or one reviewer/source, fail on held-out folios, or depend on post-hoc feature definitions.

Stop: suspend if EXP-001 alignment is not reliable, strata are too sparse, Currier/hand attribution provenance is missing, or remaining analyses would be parameter rotation.

## Expected outputs

- `experiments/EXP-002/preregistration.json`
- `experiments/EXP-002/coverage.csv`
- `experiments/EXP-002/distributions.csv`
- `experiments/EXP-002/control_results.json`
- `experiments/EXP-002/held_out_results.json`
- `experiments/EXP-002/limitations.md`

Permitted language: “observed association” with scope and controls. Prohibited language: translation, meaning, identified plant, proof of language identity, or image-caused Currier distinction.
