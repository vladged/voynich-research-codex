# EXP-001B blinded manual review packet

This packet is for direct visual annotation only. Do not open `private_review_mapping.json` until reviews are complete and locked. It contains imported sampling labels that must not influence review.

## Files for the reviewer

- `blinded_review.csv` — the only annotation file to edit.
- `contact_sheet_herbal_12.png` — 12 shuffled comparison images, labeled only by review ID.
- `contact_sheet_remaining_14.png` — the remaining 14 shuffled images, labeled only by review ID.
- `experiments/EXP-001/visual_review_rubric.md` — mandatory class and counting definitions.

The contact sheets are navigation aids. Open the exact full-resolution `image_locator` before completing a row; do not review from the thumbnail alone. The embedded derivative may display a folio header, but the packet supplies no Currier, hand, section, or quire labels.

## Prohibited review behavior

Do not consult `input_manifest.json`, `private_review_mapping.json`, the IVTFF transcription, imported metadata, or prior classifications while reviewing. Do not identify plants or other objects, assign functions, infer text meaning or language, or infer cultural, geographic, historical, or manuscript origin from resemblance. Use only the broad appearance classes in the rubric.

Do not edit `folio`, `side`, `image_locator`, or `review_id`.

## How to fill each field

- `reviewer`: stable reviewer identifier, not a free-form interpretation. Required for `reviewed` rows.
- `review_status`:
  - `queued` — image not inspected; leave all annotation and confidence fields blank.
  - `in_progress` — inspection started but the row is incomplete.
  - `reviewed` — exact full-resolution image inspected and every required annotation/count/confidence field completed.
  - `blocked` — exact image, folio identity, crop, or visibility prevents application of the rubric; explain in `problems`.
  - `conflict` — independent reviews disagree or the rubric yields unresolved alternatives; explain both in `problems`/`notes`.
- `illustration_class`: one or more allowed broad classes separated by semicolons, for example `plant_like;leaf_like`. `text_only` must appear alone. Use no terms outside the rubric.
- `object_types`: distinct allowed broad classes visibly present, separated by semicolons; do not list duplicate instances. For a completed `text_only` row this may be empty.
- `text_region_count`: non-negative integer count of spatially separate text blocks under the rubric.
- `label_count`: non-negative integer count of isolated short text units under the rubric; this is not a token or meaning count.
- `running_text_count`: non-negative integer count of visible running-text baselines; exclude isolated labels.
- `folio_identity_confidence`: number from 0 to 1 for confidence that the inspected image matches the queued folio/side.
- `image_source_confidence`: number from 0 to 1 for confidence that the exact queued image was accessible, complete enough, and used. This does not upgrade SRC-006 provenance.
- `illustration_class_confidence`: number from 0 to 1 for application of the allowed broad visual classes.
- `object_types_confidence`: number from 0 to 1 for the distinct object-type set.
- `text_regions_confidence`: number from 0 to 1 covering `text_region_count`, `label_count`, and `running_text_count` under the rubric.
- `problems`: visible crop, ambiguity, damage, alignment concern, unreadable area, or rule conflict. Do not put interpretations here.
- `notes`: concise direct-observation or counting clarification only. Do not identify or interpret content.

A confidence of `1.0` means clear under this rubric, not certainty about identity or meaning. A `reviewed` row is invalid if reviewer, illustration class, any of the three counts, or any confidence field is blank. Use integer zero when a completed count is directly observed as zero.

## Lock, validate, and merge

1. Save the completed CSV under a new filename; keep the original packet unchanged.
2. Dry-run the merge:

   ```powershell
   $env:PYTHONPATH='src;.'
   .venv\Scripts\python.exe scripts/merge_exp001b_blinded_reviews.py path\to\completed_blinded_review.csv
   ```

3. Resolve every reported error. Confirm the reported reviewed-row count with the reviewer.
4. Only then update the canonical annotation file:

   ```powershell
   .venv\Scripts\python.exe scripts/merge_exp001b_blinded_reviews.py path\to\completed_blinded_review.csv --write
   ```

The merge verifies review IDs and immutable locator fields against the private mapping. It does not copy imported Currier, hand, section, or quire labels into `visual_annotations.csv`.

## Regeneration

Regenerate this packet deterministically with:

```powershell
$env:PYTHONPATH='src;.'
.venv\Scripts\python.exe scripts/generate_exp001b_review_packet.py
```

Regeneration overwrites the blank blinded CSV and contact sheets. Do not run it over completed reviewer work.
