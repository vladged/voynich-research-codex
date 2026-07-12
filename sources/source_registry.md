# Source Registry

Register all manuscript images, transcriptions, metadata tables, papers, and code before using them.

## Source classes

| Class | Examples | Notes |
|---|---|---|
| Primary image/catalog | Yale Beinecke MS 408 images/catalog | Best source for folio images and institutional metadata |
| Transcription | EVA, Takahashi, other interlinear files | Always record version and normalization |
| Analytical metadata | Currier labels, scribe labels, sections | These are interpretations, not manuscript facts |
| Scholarly papers | peer-reviewed or preprint computational work | Record method and limitations |
| Research websites | Voynich.nu, VIB, blogs | Useful leads; classify as secondary unless source files are primary |

## Rules

- Do not modify raw files.
- Record checksums for downloaded data.
- Record access date and source version.
- Treat transcription and section labels as interpretations.
- Do not mix sources without documenting alignment.

## Inspected code sources

## SRC-006 — local PDF derivative

- Local path: `data/raw/Voinich_Manuscript.pdf`
- Status: `unregistered_local_derivative`
- Type: manuscript image PDF derivative; origin unknown
- Size: 118,428,581 bytes; 214 pages
- SHA-256: `b90d18f2ea08427e1a6fb10b0eec571786e2e44914c5be8cb9f93efec9f14abc`
- Origin URL, acquisition date, owner/maintainer, version, and derivative chain: unknown
- License/usage: unknown; do not redistribute or infer permission from local possession
- Use decision: bounded local rendering for explicitly selected EXP-001B folios only
- Limitation: this registration does not establish equivalence to Yale's current primary images and must not be cited as Yale provenance

## SRC-005 — `vladged/voynich-lab-starter`

- URL: https://github.com/vladged/voynich-lab-starter
- Owner/maintainer: Vlad Gedgafov
- Accessed: 2026-07-11
- Version: git commit `a75d45fe10615f0da447b1099f1b4b3c8a7e8c1b`
- Type: analytical code repository
- License/usage: MIT License; copyright 2026 Vlad Gedgafov
- Coverage: IVTFF parser, corpus model, descriptive analyses, CLI/MCP patterns, visual annotation validation, crib/candidate scoring, packaging, and tests
- Limitation: candidate-meaning scoring is exploratory historical behavior, not accepted meaning logic or semantic validation
- Use decision: reuse packaging patterns and selected non-semantic tests; quarantine or rewrite crib scoring/tests

## Image-first acquisition leads

These entries are leads, not yet acquired evidence. Before use, create a full JSON registry record with owner, access date, version/snapshot, coverage, rights, limitations, and checksum for downloaded files. Do not infer an identification from catalog wording or resemblance.

### Voynich primary images

| Lead | URL | Intended use | Status and caution |
|---|---|---|---|
| Yale Digital Collections, Beinecke MS 408 | https://collections.library.yale.edu/catalog/2002046 | Authoritative catalog record, folio images, image identifiers and metadata | Primary lead. Verify IIIF/image rights, folio sequence, foldouts, missing pages, and current manifest before a bounded pilot. |
| Beinecke Voynich Manuscript collection highlight | https://beinecke.library.yale.edu/collections/highlights/voynich-manuscript | Institutional context and route to catalog/images | Institutional overview; do not substitute narrative descriptions for folio observations. |

### Transcription, Currier, hands, sections, and foliation

| Lead | URL | Intended use | Status and caution |
|---|---|---|---|
| René Zandbergen, transliteration resources | https://voynich.nu/transcr.html | Identify a specific interlinear/IVTFF transcription and version | Secondary-maintained transcription lead. Freeze exact file/version/checksum; transcription and token boundaries are interpretations. |
| IVTFF format specification | https://voynich.nu/software/ivtt/IVTFF_format.pdf | Interpret page variables, loci, illustration codes, Currier labels, hands, and quire fields | Format documentation, not independent validation. Record the specification revision used. |
| René Zandbergen, writing system/hand tables | https://voynich.nu/writing.html | Lead for Currier A/B, Currier hands, Davis hands, and folio-level differences | Analytical secondary source. Trace labels to Currier and Davis publications; retain conflicts and unknowns. |
| Lisa Fagin Davis, “How Many Glyphs and How Many Scribes?” | https://muse.jhu.edu/article/754633 | Primary scholarly argument and criteria for five scribal-hand labels | Peer-reviewed analytical attribution, not manuscript fact. Record page-level label source and competing analyses. |
| Voynich.nu manuscript structure | https://voynich.nu/descr.html | Leads for foliation, quires, foldouts, missing leaves, and conventional sections | Secondary synthesis. Cross-check against Yale catalog/images and codicological scholarship. |
| Claire Bowern, Voynich resources | https://campuspress.yale.edu/clairebowern/voynich-resources/ | Curated route to images, papers, and research resources | Discovery aid; register and cite the underlying sources rather than this list when used analytically. |

### Historical comparison collections

| Class | Lead | URL | Intended use and caution |
|---|---|---|---|
| Medieval herbals | British Library Egerton MS 747, *Tractatus de herbis* | https://searcharchives.bl.uk/ | Catalog-led herbal comparison candidate; search by shelfmark. Verify current digitized-image availability and rights. |
| Medieval herbals | British Library Add MS 41623, illustrated Herbal (“Codex Bellunensis”) | https://searcharchives.bl.uk/catalog/032-002085314 | Northern Italian illustrated-herbal lead. Catalog identification supplies context only; sample by rule, not perceived similarity. |
| Medieval herbals | British Library Add MS 8928, illustrated *Herbarius* | https://searcharchives.bl.uk/catalog/032-003359598 | Earlier herbal/control lead. Current catalog reports image availability may be limited; do not scrape unavailable content. |
| Medieval herbals | Wellcome Collection Pseudo-Apuleius herbal image record | https://wellcomecollection.org/works/xqpaugvp | Digitized historical reproduction lead with explicit catalog provenance and rights notes. It is a reproduction, not the original manuscript image source. |
| Zodiac/astrology | British Library Harley MS 2269, astrological compendium | https://searcharchives.bl.uk/catalog/040-002024123 | Zodiac/astrological layout candidate; catalog currently notes digital images unavailable. Retain as a lead, not usable image evidence yet. |
| Zodiac/astrology | British Library Egerton MS 848 | https://searcharchives.bl.uk/catalog/032-001983913 | Zodiac-man, volvelle, diagram, and calendar comparison lead; verify digitization and date/region metadata. |
| Zodiac/astrology | British Library digitised manuscripts portal | https://www.bl.uk/collection/digitised-manuscripts-archives | Institution-level discovery pool for bounded, stratified comparison candidates | Availability is changing after the British Library cyber-attack; record access state per item. |
| Pharmacological/apothecary | British Library Egerton MS 747 | https://searcharchives.bl.uk/ | Includes medical/pharmacological material as well as illustrated plants; separate content strata by folio/catalog description. |
| Pharmacological/apothecary | British Library Add MS 41623 | https://searcharchives.bl.uk/catalog/032-002085314 | Herbal, medicinal, and related pharmacological comparison lead; do not infer Voynich function from shared page forms. |
| Pharmacological/apothecary | Wellcome Collection search | https://wellcomecollection.org/collections | Discovery pool for pharmacy, materia medica, apothecary, and medical manuscripts | Freeze exact work IDs, catalog metadata, rights, and image provenance before comparison. |

### Acquisition order

1. Verify the Yale image manifest and one exact IVTFF transcription/version.
2. Reconcile folio, side, quire, section, Currier, and hand labels with explicit source attribution.
3. Pilot only a small, stratified Voynich set.
4. Build bounded historical candidate queues with matched negative controls.
5. Download nothing in bulk until rights, manifests, sampling rules, and storage locations are approved.
