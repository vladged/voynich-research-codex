from __future__ import annotations

from typing import Any

DEFAULT_SCORING_WEIGHTS = {
    "section_association": 1.0,
    "visual_context_association": 1.0,
    "positional_consistency": 0.5,
    "morphological_consistency": 0.5,
    "cross_crib_consistency": 1.0,
    "contradiction_penalty": 1.0,
    "coverage": 0.5,
}

SCORING_FORMULA = (
    "support_score = sum(weight[factor] * factor_value for known factors). "
    "Unknown factors are omitted rather than treated as zero. Scores are support "
    "scores for comparing hypotheses, not probabilities."
)


def calculate_support_score(
    factors: dict[str, float | None],
    *,
    weights: dict[str, float] | None = None,
) -> float:
    active_weights = DEFAULT_SCORING_WEIGHTS | (weights or {})
    score = 0.0
    for factor, value in factors.items():
        if value is None:
            continue
        score += active_weights.get(factor, 0.0) * value
    return round(score, 3)


def compare_candidate_results(candidate_results: list[dict[str, Any]]) -> dict[str, Any]:
    ranked = sorted(
        candidate_results,
        key=lambda candidate: (
            candidate["support_score"],
            candidate["meaning"],
        ),
        reverse=True,
    )
    return {
        "ranking_basis": "support_score descending; ties sorted by meaning for determinism",
        "formula": SCORING_FORMULA,
        "ranked_candidates": [
            {
                "rank": index,
                "meaning": candidate["meaning"],
                "support_score": candidate["support_score"],
                "factors": candidate["factors"],
            }
            for index, candidate in enumerate(ranked, start=1)
        ],
    }
