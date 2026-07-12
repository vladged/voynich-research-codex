# Derived image storage audit

Date: 2026-07-12  
Scope: repository hygiene and image provenance for EXP-001 and `data/derived/pilot_botanical_alignment/`. This audit makes no manuscript, illustration-identification, or decipherment claim.

## Audit question and inspected records

Classification: source provenance, folio acquisition/alignment, and repository hygiene.

Inspected:

- `data/derived/pilot_botanical_alignment/manifest.json`
- `.gitignore`
- `data/metadata/source_registry.json`
- `sources/source_registry.md`
- `experiments/EXP-001/input_manifest.json`
- `experiments/EXP-001/folio_image_metadata.json`
- `experiments/EXP-001/results.md`
- Git's tracked-file inventory, `.gitattributes`, and Git LFS inventory

Evidence for this audit is the repository state at the audit date. The control is comparison among the declared scopes, manifest counts, filesystem counts, and Git-tracked counts. A later source record, checksum, rendering script, or independently verified image mapping may change the storage recommendation.

## Direct inventory observations

| Item | Git state | Count/size | Classification | Provenance/reproducibility status |
|---|---|---:|---|---|
| `data/derived/pilot_botanical_alignment/*.png` | Committed as ordinary Git blobs | 177 files; 467,702,866 bytes (446.04 MiB) | Rendered derivatives, not raw source images | Manifest says they were rendered from a local PDF with PyMuPDF, scale 2, no alpha, at 1224 x 1584 pixels. No rendering script was found, and the PDF checksum is absent, so exact regeneration is not yet repository-reproducible. |
| `data/derived/pilot_botanical_alignment/manifest.json` | Committed | 1 file; 177 folio entries | Derived metadata/annotation record | Should remain committed. It contains the rendering recipe, folio-to-PDF mapping, transcription metadata, and five reviewed annotations, but needs provenance correction and scope separation. |
| `data/raw/Voinich_Manuscript.pdf` | Not tracked; explicitly ignored | Manifest reports 118,428,581 bytes and 214 pages | Raw/derivative manuscript source container (the upstream derivative chain is not registered) | Local input is absent from Git. The manifest gives size but no checksum, URL, owner, access date, license/usage note, version, or snapshot date. It is not registered as its own source. |
| Other tracked image/PDF extensions | None found outside the 177 PNGs | 0 | N/A | Git LFS has no tracked files and the repository has no `.gitattributes`. |

The tracked PNG list is exactly the set of image-like files reported by `git ls-files` at audit time. No files were deleted in this audit.

## Scope inconsistencies

1. The derived manifest declares: “Five-folio pilot only.” It nevertheless contains 177 folio entries and reports `direct_match_manifest_entries: 177`.
2. The directory contains, and Git tracks, 177 PNGs rather than five. The five reviewed entries are `f1r`, `f1v`, `f2r`, `f2v`, and `f3r`; 172 entries have an `unreviewed` main-illustration-region status.
3. The manifest's five reviewed records are not isolated as a declared pilot list. Because folios are ordered lexically/data-generatively, the first five manifest entries are `f100r`, `f103r`, `f103v`, `f104r`, and `f104v`, not the reviewed five.
4. EXP-001 is a separate 12-record metadata pilot. Its results state that Yale image alignment was not reviewed and its input manifest says no image or IIIF manifest was downloaded or inspected. That statement is internally consistent for EXP-001, but it is easy to confuse with the adjacent five-reviewed-folio/177-render directory. The relationship between the 12 EXP-001 records and the derived manifest is not declared.
5. Some folios overlap between the two datasets, but their purposes and evidence differ. For example, EXP-001 treats its image fields as unreviewed imported metadata, whereas the derived manifest contains five direct visual-region reviews. Neither file should be read as validating the other.
6. The derived manifest calls the PDF path a source but does not connect it to a source-registry ID. `SRC-002` is only a Yale catalog/image lead with no access date or verified image locator. The repository therefore does not establish that the local PDF, its page images, and Yale's current primary images are the same acquisition/version.

## Storage decision

| Material | Recommendation | Reason |
|---|---|---|
| 172 unreviewed bulk-render PNGs | Regenerate locally after reproducibility prerequisites are added; remove from ordinary Git in a separately reviewed cleanup | They are large, mechanically rendered intermediates with no reviewed visual annotation. Ordinary Git stores about 446 MiB for the complete PNG set. |
| Five reviewed-folio PNGs | Prefer regeneration locally; use Git LFS only if stable pixel-identical images are required to audit bounding boxes | Their annotations depend on the rendered coordinate frame, so reviewers need access to the exact pixels. A deterministic renderer plus verified input checksum is preferable. Until that exists, do not delete these five merely because they are derivatives. |
| Raw PDF | Keep outside ordinary Git. Consider Git LFS only after rights/usage, provenance, and project distribution needs are explicitly resolved | It exceeds GitHub's ordinary 100 MB per-file limit and has already caused a push rejection. LFS does not resolve missing rights or provenance. |
| JSON manifests and annotation metadata | Keep in ordinary Git | They are small, diffable, essential research records and should survive regeneration of binary derivatives. |

Git LFS is not the first recommendation for the 172 unreviewed PNGs: it would move binary storage but would not correct overbroad scope or missing reproducibility. LFS is a reasonable fallback for a bounded, immutable validation image set when exact pixels cannot be reliably regenerated and distribution is permitted.

## `.gitignore` decision

The rule `data/derived/pilot_botanical_alignment/*.png` was added during this audit. This is a safe forward-looking guard because it does not untrack or delete the 177 already committed PNGs, and the manifest remains unignored. It prevents additional rendered PNGs in this directory from being accidentally added while the storage migration is unresolved.

A repository-wide rule such as `data/derived/**/*.png` was not added. Other future experiments may intentionally version small image fixtures or use LFS, so a broad policy would require a separate decision.

## Required actions before binary cleanup

1. Register the exact PDF as a derivative source with origin URL/local acquisition path, owner/maintainer, access date, usage/license note, snapshot/version, coverage, limitations, byte size, and SHA-256 checksum. Link it to, but do not equate it with, `SRC-002` unless that derivative chain is verified.
2. Commit a deterministic rendering script that records PyMuPDF version, page-selection logic, matrix, color/alpha settings, output naming, and output checksums. Test regeneration against at least the five reviewed PNGs.
3. Split or rename scopes explicitly: a five-folio reviewed annotation manifest, a 177-folio render/index manifest, and the independent 12-record EXP-001 metadata pilot. Cross-reference them only where their evidence genuinely overlaps.
4. Add a declared `pilot_folios` field containing the reviewed five, or place those records in a dedicated manifest. Do not infer pilot membership from array order or review status.
5. Add SHA-256 checksums for retained validation images or a generated checksum inventory.
6. After those records exist, review a separate change that untracks the 172 bulk renders and decides whether the five validation renders are regenerated or migrated to LFS. History rewriting is unnecessary unless repository size itself must be reduced for fresh clones; merely deleting files in a new commit will not remove old blobs from history.

## Audit conclusion

The current repository mixes three scopes: a stated five-folio visual pilot, a 177-render derived corpus, and a separate 12-record EXP-001 metadata pilot. The binary files are described as derivatives, but exact regeneration is not yet reproducible because the raw input checksum and rendering script are missing. Manifests should remain committed. New pilot PNGs should remain ignored pending a controlled cleanup, and no existing image should be deleted until the five reviewed annotation frames can be reproduced or preserved through an explicit LFS decision.
