# EXP-002: External historical image resemblance

Status: proposed; planning only. “Resemblance” means similarity under declared visual features, not common authorship, copying, origin, function, subject, or meaning.

## Classification and question

Classification: historical provenance, source provenance, illustration/text correlation, and mixed workflow.

Question: do broad Voynich illustration classes have closer measured visual neighbors in selected historical manuscript classes than in matched negative controls?

## Candidate source classes

- Illustrated medieval/early Renaissance herbals.
- Astronomical, astrological, calendrical, and zodiac manuscripts.
- Medical, pharmaceutical, pharmacological, and apothecary manuscripts.
- Negative controls matched by date/region/material where possible: devotional, legal, chronicle, or literary manuscripts not selected for the target visual class.

Each item must retain institution, shelfmark, folio/page, date range, region attribution, image URL/IIIF manifest, access date, rights, and catalog wording. Catalog identifications are source assertions, not facts inferred by this project.

## Method

1. Predeclare Voynich classes and comparison features before searching individual matches: page layout, contour organization, component count, symmetry/radial structure, color palette, line density, figure-object relations, and container/diagram geometry.
2. Build a bounded, stratified candidate queue from institutional catalogs; avoid collecting only visually striking examples.
3. Have reviewers score anonymized/cropped pairs using a fixed rubric, including “no meaningful resemblance.” Record inter-reviewer agreement.
4. Run feature-based nearest-neighbor retrieval only as candidate generation. Keep model/version, crop, resizing, and embedding provenance.
5. Compare target-class distances with matched negative controls and shuffled class labels. Correct for multiple searches.
6. Report nearest examples alongside equally close counterexamples and within-manuscript variation.

## Success, falsification, and stopping

- Success: a reproducible shortlist and calibrated similarity distribution. This supports only a descriptive resemblance claim.
- Falsification: similarity is no greater than controls, is unstable across crops/features/reviewers, or is driven by generic manuscript layout.
- Stop if image rights/provenance are unclear, comparison coverage is too biased, or remaining searches repeat the same class without a new control.

## Planned outputs

- `experiments/EXP-002/source_manifest.json`
- `experiments/EXP-002/comparison_rubric.md`
- `experiments/EXP-002/pair_scores.csv`
- `experiments/EXP-002/control_results.json`
- `experiments/EXP-002/candidate_queue.json`

No external image is evidence of what a Voynich illustration depicts. No provenance or transmission claim may be inferred from resemblance alone.
