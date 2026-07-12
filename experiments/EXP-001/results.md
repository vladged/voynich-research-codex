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

## Alignment review status

The bounded review recorded in `alignment_review.json` checked all 12 pilot records against the local IVTFF snapshot and the existing PDF-render manifest. All 12 transcription locators resolve to page headers in the checksummed `ZL3b-n.txt` snapshot. The recorded section, Currier, and hand values agree with the local IVTFF `$I`, `$L`, and `$H` page variables respectively. This is verification of faithful source import, not independent validation of those analytical labels.

Eleven records have a single matching entry in the local render manifest and therefore a provisional zero-based PDF page index. Their exact Yale image/IIIF locators and Yale image identifiers remain unverified, and the local PDF's derivative relationship to the Yale source is not registered. `f85r2` has no render-manifest entry or PDF page index and remains blocked pending foldout/panel alignment against an authoritative Yale image structure.

These are Level 0 observations about repository records and locator consistency. They do not revise the provisional EXP-001 conclusions or support illustration identification, meaning, or decipherment.

## Full folio universe metadata

`full_folio_image_metadata.json` contains the union of all page loci parsed from the checksummed local SRC-004 snapshot and all folios in the available local render manifest. The union has 227 unique records: 177 occur in both sources, 50 occur only in the transcription metadata, and none occur only in the image manifest. Side parsing yields 112 recto records, 114 verso records, and one `unknown` record (`fRos`), whose nonstandard locus is preserved rather than forced into a side.

The Level 1 descriptive tables in `full_folio_distributions.json` count imported source labels. The IVTFF `$I` mapping produces 129 herbal, 25 marginal-stars, 19 biological, 16 pharmaceutical, 12 zodiac, 11 cosmological, 8 astronomical, and 7 text-only records. The imported IVTFF `$L` field contains 114 A, 83 B, and 30 unknown records. The imported IVTFF `$H` field contains 113 records labeled 1, 46 labeled 2, 33 labeled 3, 27 labeled 4, 7 labeled 5, and one literal `@` value. The `@` value is retained as source data and is not interpreted here.

The full table has no reviewed image classes: `has_image` remains null, illustration and object classes remain empty, and region/count fields remain unavailable for every record. The section-by-Currier, hand-by-Currier, and section-by-hand tables are descriptive cross-counts only. No significance test, association statistic, semantic inference, or language-identity claim was computed.
