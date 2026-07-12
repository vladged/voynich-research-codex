# EXP-003: Plant-like morphology similarity

Status: proposed; planning only. The unit is a `plant_like` drawing or component. It must not be assigned a botanical species or treated as a faithful botanical depiction.

## Classification and question

Classification: illustration/text correlation, historical provenance, and mixed workflow.

Question: under a predeclared morphology rubric, are Voynich plant-like drawings more similar to documented real-plant morphology references, historical herbal drawing conventions, or matched synthetic/control forms?

## Inputs

- Source-registered Voynich image regions with independent annotation and uncertainty.
- Historical herbal folios selected by catalog/shelfmark and sampling rule, not resemblance.
- Modern botanical morphology references or herbarium images used only for structural feature definitions, never automatic species naming.
- Controls: shuffled components, procedurally recombined roots/stems/leaves, non-botanical branching forms, and historical plant drawings outside the target sampling frame.

## Predeclared features

- Overall architecture: single/multiple stems, branching degree, bilateral/radial organization.
- Leaf-like components: count, attachment pattern, relative position, margin complexity, and shape descriptors.
- Root-like components: branching, symmetry, thickness changes, and relation to the stem axis.
- Flower/fruit-like terminal structures: count, repetition, radial organization, and attachment.
- Drawing conventions: outline duplication, component repetition, impossible overlap, scale inconsistency, and composite-looking transitions.

These are visible-form descriptions. Terms such as leaf-like and root-like do not identify depicted organs or taxa.

## Method and controls

1. Freeze a small pilot sampled without consulting candidate plant names.
2. Segment components under a documented rule; retain original and derived-image provenance.
3. Two reviewers score the rubric blind to comparison-group labels; report agreement and ambiguous cases.
4. Compare feature distributions among Voynich, historical-herbal, real-morphology, and control sets with uncertainty intervals and permutation baselines.
5. Use distance/embedding methods only after the rubric baseline. Test crop, scale, color-removal, and segmentation sensitivity.
6. Hold out complete folios/manuscripts; never split variants of one image across development and validation.

## Success, falsification, and stopping

- Success: a reproducible statement about relative morphological-feature similarity, limited to the sampled sets and preprocessing.
- Falsification: results do not exceed controls, reverse under reasonable segmentation, or are driven by generic branching/outline style.
- Stop if component boundaries cannot be reviewed reliably, comparison sampling is biased, or results invite species-name rotation without new evidence.

## Planned outputs

- `experiments/EXP-003/input_manifest.json`
- `experiments/EXP-003/morphology_rubric.md`
- `experiments/EXP-003/component_annotations.csv`
- `experiments/EXP-003/baseline_results.json`
- `experiments/EXP-003/sensitivity_results.json`
- `experiments/EXP-003/limitations.md`

Permitted conclusion: relative visual/morphological similarity under stated features. Prohibited conclusion: a real-species identification, intended medicinal use, geographic origin, textual meaning, or decipherment.
