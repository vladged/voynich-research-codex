# EXP-001B results

Status: **analysis stopped — no reviewed annotation rows**.

## Validation and join

`visual_annotations.csv` passes structural validation: 26 queue rows, zero reviewed rows, and no validation errors. The analysis joins only rows whose `review_status` is `reviewed` to `experiments/EXP-001/full_folio_image_metadata.json` by exact `(folio, side)`. Consequently, zero rows were eligible and zero rows were joined.

This is a Level 0 observation about the dataset state. Queued rows and imported SRC-004 section, Currier, hand, and quire labels were not treated as reviewed visual evidence.

## Requested descriptive tables

The machine-readable empty tables are in `descriptive_analysis.json`.

| Table | Result |
|---|---|
| section × Currier × reviewed illustration class | Empty; 0 reviewed rows |
| section × Currier × object types | Empty; 0 reviewed rows |
| herbal A vs herbal B visual-class counts | A: 0 reviewed folios and no class counts; B: 0 reviewed folios and no class counts |
| herbal A vs herbal B `label_count` summaries | Both groups: n=0; min, max, mean, and median unavailable |
| herbal A vs herbal B `running_text_count` summaries | Both groups: n=0; min, max, mean, and median unavailable |
| hand × Currier × visual class | Empty; 0 reviewed rows |

No absence-of-pattern claim follows from an empty reviewed dataset.

## Within-section shuffled-label controls

No section contains reviewed rows from both imported A and B groups, so no within-section shuffle was run. There is no test statistic and no p-value. Running permutations over queued or empty annotations would not be a valid control.

## Stop report

- Tried: schema/queue validation, reviewed-row filter, exact folio/side join, eligibility check for descriptive tables, and within-section A/B control eligibility.
- Result: the dataset is structurally valid but contains no reviewed visual observations.
- What remains possible: complete exact-image reviews under the rubric, validate again, then rerun `scripts/analyze_exp001b_annotations.py`.
- Evidence required to reopen analysis: at least one valid reviewed row for descriptive reporting; reviewed A and B rows within the same section for a within-section shuffle. Adequacy for any p-value must be separately preregistered and assessed before testing.
- What must not be claimed: any visual difference, similarity, association, object identity, meaning, language identity, origin, function, or manuscript-wide pattern.

## Image provenance status

The 26 selected renders remain reproducible under `render_manifest.json` with pinned PyMuPDF 1.26.3. Their PDF source is SRC-006, explicitly an `unregistered_local_derivative`; this technical reproducibility does not establish authoritative Yale provenance.
