# EXP-001 manual visual-review rubric

Status: protocol only. The example CSV rows are hypothetical training examples, not observations or evidence about the named folios.

## Purpose and review unit

This protocol supports reproducible Level 0 visual observations for one aligned folio side or explicitly named panel at a time. Reviewers must use the exact image locator recorded in the row, confirm the folio/side before annotation, and inspect the full image at sufficient resolution. If identity or visibility is inadequate, use `unknown`, set `annotation_status` to `blocked` or `conflict`, describe the problem, and do not guess.

Record direct visual form only. Imported section, Currier, hand, and quire labels remain source metadata and must not influence visual classification or counting.

## Allowed broad visual classes

Only these values may be used in `illustration_class` and `object_types`:

| Class | Operational description |
|---|---|
| `plant_like` | A connected form broadly resembling a whole plant arrangement. This does not identify a plant. |
| `root_like` | A branching or tapering lower form visually attached to, or positioned as the lower part of, a plant-like form. |
| `leaf_like` | A repeated blade-, lobe-, or frond-like form attached to a stem-like axis. |
| `flower_like` | A terminal or clustered radial/petal-like form. |
| `container_like` | A bounded vessel-shaped form with an opening, rim, base, or enclosed body. This makes no claim about function. |
| `star_like` | A small radiating or pointed form. This does not identify an astronomical object. |
| `circular_diagram` | One or more circles/rings organized as a diagram-like composition. This makes no claim about subject. |
| `human_figure_like` | A form with an apparent head-and-limb arrangement. This does not identify a person, anatomy, action, or role. |
| `tube_like` | An elongated bounded form resembling a tube, channel, or pipe in shape only. |
| `text_only` | Running text and/or labels are visible, with no separately countable non-text visual object under this rubric. |
| `unknown` | The form cannot be assigned reliably to another allowed class because of ambiguity, damage, crop, resolution, overlap, or reviewer uncertainty. |

Multiple classes are allowed when they describe different visible components. Do not use `text_only` together with another visual class. Use `unknown` alone for a wholly indeterminate page; it may accompany a known class only when a separate object is indeterminate.

## Object and count rules

### `object_types`

`object_types` is the set of distinct allowed broad classes visibly present, not a count of instances. Include each class at most once. A whole plant-like composition may therefore have `plant_like`, `root_like`, `leaf_like`, and `flower_like` if each component is separately visible under the definitions. Do not split a continuous line merely because it crosses text. Do not infer hidden or damaged components. Use `[]` only when `text_only` is assigned and the reviewer found no separately countable visual object; otherwise use `unknown` when classification is unresolved.

### `text_region_count`

Count spatially separate blocks of text, regardless of how many lines each contains.

- Lines form one region when they share alignment and spacing and are not separated by a clear illustration boundary or a gap at least comparable to one normal text-line height.
- Text wrapping around one illustration may form multiple regions when the blocks are spatially disconnected.
- Marginal additions count separately when visibly detached from the main block.
- Do not count the repository/PDF viewer header, folio label supplied by the image derivative, modern annotations, or catalog overlays.
- If a block-versus-label distinction is unresolved, record the lower defensible count, explain the alternative, and reduce `text_regions` confidence.

### `label_count`

Count isolated short text units visibly associated with, adjacent to, or embedded among graphical forms and spatially detached from running text. Count the visual unit, not its presumed word count or meaning.

- A continuous short glyph string is one label.
- Two strings separated by a clear label-sized gap are two labels.
- A short final line aligned with a running-text block is not a label solely because it is short.
- Do not use transcription tokenization to decide the visual count.
- Illegible but visibly bounded glyph strings may be counted with reduced confidence.

### `running_text_count`

Count visible lines belonging to running-text regions, not tokens, words, glyphs, paragraphs, or transcription loci.

- A line interrupted by an illustration but clearly continuing at the same baseline counts once.
- Two distinct baselines count as two lines.
- Labels are excluded.
- Blank ruling, decoration, and modern headers are excluded.
- If cropping obscures either end but a baseline is visible, count the line and note the crop.

## Review procedure

1. Confirm image source, locator, version/checksum where available, folio label, side/panel, and crop boundaries.
2. Review without displaying imported section, Currier, hand, or transcription classifications when practical.
3. Assign `illustration_class`, then list the distinct `object_types` using only the allowed vocabulary.
4. Count text regions, labels, and running-text lines using the rules above. A reviewed row must use integers, including zero where directly observed; do not use null for completed counts.
5. Fill every uncertainty entry independently. A row marked `reviewed` must give a numeric confidence from 0 to 1 for every uncertainty dimension. Null confidence is reserved for incomplete, blocked, or unreviewed work.
6. Record ambiguity and plausible allowed alternatives. Preserve disagreements as `conflict`; do not average them silently.
7. Have a second reviewer independently review any row intended for a controlled comparison. Resolve only rule-application differences; retain genuine disagreement.

Confidence is evidence-specific: `1.0` means clear under this rubric, not certainty about meaning. Suggested anchors are 0.9 for clear and unobscured, 0.7 for minor ambiguity, 0.5 for substantial ambiguity with a defensible choice, and below 0.5 when `unknown`, `blocked`, or `conflict` is generally more appropriate.

## Prohibited inferences

Reviewers must not record:

- plant species, genus, family, or medicinal identification;
- claims about an object's function or use;
- glyph, label, token, line, or passage meaning;
- cultural, geographic, chronological, authorship, or provenance inference from visual resemblance;
- anatomical identity, named person, astronomical identity, or diagram subject;
- agreement with an imported label as independent evidence.

Terms such as “plant,” “root,” “star,” “human,” “container,” and “tube” are permitted only in the `_like` or operational class forms above. They describe appearance, not identity.

## Example-row policy

`visual_review_template.csv` contains three rows using existing pilot folio IDs solely to demonstrate CSV encoding, allowed classes, counts, and complete confidence fields. The locators begin with `EXAMPLE ONLY`; values were not produced by a visual review and must not be merged into `folio_image_metadata.json`, `full_folio_image_metadata.json`, results, distributions, hypotheses, or claim validations. Delete or replace an example row before conducting real review.
