# Codex prompt: claim gate

Before promoting any claim, create a claim validation record.

Use:
- `templates/claim_validation.template.json`
- `policy.json`
- `scripts/claim_gate.py`

Do not promote a claim if the gate rejects it.

For Level 2+ claims, require at least one experiment and one control.
For Level 3+ claims, require held-out validation.
Level 5 decipherment claims are blocked by default.
