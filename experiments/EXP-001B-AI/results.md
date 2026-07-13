# EXP-001B-AI results

Status: **smoke review generated; audit failed; remaining review and skeptic stages stopped**.

The project treats plant identification as a prohibited conclusion unless independently supported by multiple external sources, reproducible feature evidence, and adversarial review. The default output is morphology, not taxonomy.

## Run record

- Run date: 2026-07-13
- Model: `gpt-5.6-sol`
- Prompt version: `001`
- Selected herbal review IDs in dry run: 12
- AI review rows generated: 1 (`R025` only)
- Raw responses preserved: 1 (`raw_responses/R025.json`)
- Skeptic rows: 0
- Reconciled rows: 0
- Canonical EXP-001B annotations modified: no
- Test status: 29 passed

The dry run selected exactly 12 blinded herbal review IDs and created no response files. The first API attempt was rejected before inference because the Structured Outputs subset does not permit JSON Schema `uniqueItems`. The unsupported keyword was removed, while duplicate-class rejection was retained in the local audit and covered by a test. A single retry then generated the R025 structured response and preserved its raw API response.

## Audit status

Audit result: **failed** (`valid: false`; 1 invalid record of 1). The saved `audit_report.json` records:

- one match against the conservative generic two-word plant-identification detector (`\b[A-Z][a-z]{2,}\s+[a-z]{2,}\b`);
- `folio_identity_confidence`, `image_source_confidence`, `illustration_class_confidence`, and `object_types_confidence` above 0.9 while `ambiguity_notes` is non-empty.

The generic two-word detector may be over-broad for ordinary sentence text, but the model output and audit report were preserved unchanged. The confidence/ambiguity flags independently require review. No model output was manually edited to obtain a passing audit.

Because the audit failed, the remaining 11 herbal API reviews were not run, the skeptic pass was not run, and reconciliation was not run. The branch can reopen only after the audit rule and confidence policy are reviewed without weakening the prohibited-inference guardrails, followed by a newly recorded audit decision.

## No-claim warning

No accepted direct botanical mapping is claimed. This stopped smoke test does not support any plant identity, object identity or function, text meaning, language identity, origin, provenance, historical transmission, decipherment, Currier association, section association, or manuscript-wide pattern. The single unaudited morphology row is not suitable for controlled comparison or claim promotion.
