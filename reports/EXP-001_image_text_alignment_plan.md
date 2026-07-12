# EXP-001: Image/text alignment plan

Status: proposed; no experiment run and no claim validated.

## Classification and question

Classification: source provenance, folio acquisition/alignment, transcription normalization, and illustration/text correlation.

Question: can a bounded pilot set of folio-side image records be reproducibly linked to the corresponding IVTFF page metadata and loci without inferring image meaning?

## Inputs and prerequisites

- Source-registered image references from an authoritative catalog, with access date, version/snapshot, usage note, and checksum for any downloaded pilot file.
- A source-registered, versioned IVTFF transcription and declared parser settings.
- Reviewed foliation/quire and section-label sources; labels remain source attributions.
- `schemas/folio_image_text_metadata.schema.json` and a validator implementing schema plus cross-reference checks.

Do not acquire a large image set. Select a small stratified pilot only after provenance is complete. Existing local images are out of scope until their manifest and source chain are verified.

## Preregistered method

1. Select a bounded pilot covering recto/verso, at least two broad source-attributed sections, and known difficult structures (for example foldouts) without selecting by a desired text pattern.
2. Create one metadata record per folio side. Record image/transcription locators, Currier/hand/quire/section attribution, broad illustration class, descriptive object types, text-region boxes, and separate uncertainty fields.
3. Parse transcription lines with fixed parser/version/settings and join only on declared folio/locus rules.
4. Have a second review pass check folio identity, side, box placement, and locus membership without seeing downstream analysis.
5. Emit an alignment table, discrepancy log, coverage report, and immutable input manifest.

## Controls and baselines

- Negative control: deliberately mismatched folio-side records must be rejected.
- Geometry control: invalid or inverted normalized boxes must be rejected.
- Locus control: a text region referencing another folio must be rejected.
- Missingness control: absent/unknown labels remain null/unknown and are not imputed.
- Independent review: compare two annotators on the bounded pilot and report agreement by field, not a single aggregate score.

## Success, falsification, and stop conditions

Success: every pilot record validates; both image and transcription provenance are present; joins are deterministic; discrepancies and unknowns remain explicit; and independent review reaches a predeclared agreement threshold for folio/side identity and region placement.

Falsification: systematic folio mismatches, irreconcilable locator ambiguity, parser loss that prevents locus recovery, or annotation rules that cannot distinguish unknown from asserted metadata.

Stop: pause if authoritative image locators or transcription version cannot be established, or if further annotation would merely repeat unresolved alignment ambiguity.

## Expected outputs

- `experiments/EXP-001/input_manifest.json`
- `experiments/EXP-001/folio_alignment.jsonl`
- `experiments/EXP-001/discrepancies.json`
- `experiments/EXP-001/review_agreement.json`
- `experiments/EXP-001/README.md`

No semantic output is permitted. Illustration labels must stay broad and descriptive; plant identifications are explicitly outside scope.
