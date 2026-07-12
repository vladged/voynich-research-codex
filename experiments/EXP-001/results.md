# EXP-001 pilot results

Status: provisional observations only. The 12 records were deliberately selected to include six imported Currier A and six imported Currier B labels and several imported illustration codes. They are not a representative sample, and their Yale image alignment has not been reviewed.

## Pipeline result

- All 12 JSON records pass `schemas/folio_image_metadata.schema.json` and duplicate folio/side checks.
- The library analysis script and `folio-metadata` CLI produced deterministic cross-tabs.
- The MCP server imports successfully after installing the declared dependencies.
- All records remain `unreviewed`; direct image-source confidence, object types, and region/count annotations are unavailable.

## Provisional observations from imported labels

- The pilot contains imported `has_image=true` values under both A and B: five of six records in each group. This reflects the purposive selection and IVTFF `$I` mapping, not independent image observation or a manuscript-wide rate.
- The imported broad classes shared by both pilot groups are `plant_like` (two records each), `marginal_star_like` (one each), and `none` (one each).
- Container-like mappings occur only in the selected A records; circular-diagram and human-figure-like mappings occur only in the selected B records. Because selection intentionally spans classes and sections, these differences are not evidence of an A/B association.
- Object-type, label-count, and running-text-count comparisons are unavailable. Empty object lists mean “not image-reviewed,” not “no objects.”

## Control status

The deterministic shuffle preserves section and can permute labels only in the selected herbal, marginal-stars, and text-only strata. Biological, cosmological, and pharmaceutical strata are nonpermutable in this pilot. No association statistic or p-value is reported because the purposive pilot and partially nonpermutable strata make inferential use inappropriate.

## Required next evidence

Verify Yale folio/image locators, independently review `has_image` and broad classes, annotate region/count fields under a declared rule, reconcile the exact transcription license/provenance, and assemble the full folio universe before estimating distributions.

Nothing here supports decipherment, plant identification, semantic interpretation, causation, or a claim that Currier A/B are languages.
