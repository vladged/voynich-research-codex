#!/usr/bin/env python3
"""Simple claim gate for Voynich research claims.

Usage:
  python scripts/claim_gate.py claim_validations/CLM-001.json policy.json

This is not a truth machine. It blocks obvious overclaims that lack required
observations, experiments, controls, or held-out validation.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

def load(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))

def gate(claim: dict, policy: dict) -> tuple[bool, list[str]]:
    messages: list[str] = []
    level = int(claim.get("claim_level", -1))
    cg = policy.get("claim_gate", {})

    if not claim.get("claim"):
        messages.append("Missing exact claim text.")
    if level < 0 or level > 5:
        messages.append("claim_level must be 0..5.")

    if cg.get("require_observations_for_claims", True):
        if not claim.get("supporting_observation_ids"):
            messages.append("Missing supporting_observation_ids.")

    if level >= 2 and cg.get("require_experiment_for_level_2_plus", True):
        if not claim.get("supporting_experiment_ids"):
            messages.append("Level 2+ claim requires supporting experiments.")

    if level >= 2 and cg.get("require_control_for_level_2_plus", True):
        if not claim.get("controls"):
            messages.append("Level 2+ claim requires controls/baselines.")

    if level >= 3 and cg.get("require_held_out_validation_for_level_3_plus", True):
        if not claim.get("held_out_validation"):
            messages.append("Level 3+ claim requires held-out validation.")

    if level >= 5 and cg.get("block_level_5_decipherment_claims_by_default", True):
        if not cg.get("allow_level_5_decipherment_claims", False):
            messages.append("Level 5 decipherment/semantic claims are blocked by policy.")

    if not claim.get("limitations"):
        messages.append("Missing limitations.")

    if claim.get("decision") in {"accepted", "supported pattern", "active hypothesis"} and messages:
        messages.append("Decision is too strong for missing evidence.")

    return (len(messages) == 0), messages

def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    claim = load(argv[0])
    policy = load(argv[1])
    passed, messages = gate(claim, policy)
    print("PASS" if passed else "REJECT")
    for msg in messages:
        print(f"- {msg}")
    return 0 if passed else 1

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
