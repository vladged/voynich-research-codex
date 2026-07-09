from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from typing import Any

from .corpus import Corpus
from .cribs import ACTIVE_STATUSES, crib_token_sequence
from .models import VoynichLine
from .scoring import SCORING_FORMULA, calculate_support_score, compare_candidate_results
from .visual_annotations import annotations_by_folio


def edit_distance(left: str, right: str) -> int:
    if left == right:
        return 0
    if not left:
        return len(right)
    if not right:
        return len(left)

    previous = list(range(len(right) + 1))
    for left_index, left_char in enumerate(left, start=1):
        current = [left_index]
        for right_index, right_char in enumerate(right, start=1):
            insertion = current[right_index - 1] + 1
            deletion = previous[right_index] + 1
            substitution = previous[right_index - 1] + (left_char != right_char)
            current.append(min(insertion, deletion, substitution))
        previous = current
    return previous[-1]


def _token_occurrences(
    lines: Iterable[VoynichLine],
    token_sequence: tuple[str, ...],
) -> list[dict[str, Any]]:
    target = tuple(token.lower() for token in token_sequence)
    if not target:
        return []

    occurrences: list[dict[str, Any]] = []
    for line in lines:
        tokens = list(line.tokens)
        lowered = [token.lower() for token in tokens]
        width = len(target)
        for index in range(0, len(tokens) - width + 1):
            if tuple(lowered[index : index + width]) != target:
                continue
            occurrences.append(
                {
                    "folio": line.folio,
                    "locus": line.locus,
                    "position": index,
                    "token_sequence": list(tokens[index : index + width]),
                    "line_initial": index == 0,
                    "line_final": index + width == len(tokens),
                    "tokens": tokens,
                }
            )
    return occurrences


def _distribution_by_page_metadata(
    corpus: Corpus,
    occurrences: list[dict[str, Any]],
    key: str,
) -> dict[str, int]:
    counts: Counter[str] = Counter()
    for occurrence in occurrences:
        page = corpus.pages.get(occurrence["folio"])
        value = page.attributes.get(key, "unknown") if page else "unknown"
        counts[value] += 1
    return dict(sorted(counts.items()))


def _section_distribution(
    occurrences: list[dict[str, Any]],
    annotations: list[dict[str, Any]],
) -> dict[str, int]:
    by_folio = annotations_by_folio(annotations)
    counts: Counter[str] = Counter()
    for occurrence in occurrences:
        annotation = by_folio.get(occurrence["folio"])
        counts[annotation["section"] if annotation else "unknown"] += 1
    return dict(sorted(counts.items()))


def _nearby_tokens(
    occurrences: list[dict[str, Any]],
    *,
    window: int = 1,
) -> dict[str, list[tuple[str, int]]]:
    left: Counter[str] = Counter()
    right: Counter[str] = Counter()
    for occurrence in occurrences:
        tokens = occurrence["tokens"]
        start = occurrence["position"]
        end = start + len(occurrence["token_sequence"])
        for distance in range(1, window + 1):
            if start - distance >= 0:
                left[tokens[start - distance]] += 1
            if end + distance - 1 < len(tokens):
                right[tokens[end + distance - 1]] += 1
    return {
        "left": left.most_common(25),
        "right": right.most_common(25),
    }


def _related_forms(
    lines: Iterable[VoynichLine],
    token_sequence: tuple[str, ...],
) -> list[dict[str, Any]]:
    if len(token_sequence) != 1:
        return []

    target = token_sequence[0]
    max_distance = 1 if len(target) <= 5 else 2
    counts = Counter(token for line in lines for token in line.basic_tokens)
    related = [
        {
            "token": token,
            "count": count,
            "edit_distance": edit_distance(target.lower(), token.lower()),
        }
        for token, count in counts.items()
        if token.lower() != target.lower()
        and 0 < edit_distance(target.lower(), token.lower()) <= max_distance
    ]
    return sorted(
        related,
        key=lambda item: (item["edit_distance"], -item["count"], item["token"]),
    )[:25]


def _visual_annotation_has_object(annotation: dict[str, Any], visual_object: str) -> bool:
    object_types = {
        obj["object_id"]: obj["type"]
        for obj in annotation.get("objects", [])
        if isinstance(obj, dict) and "object_id" in obj and "type" in obj
    }
    if any(object_type == visual_object for object_type in object_types.values()):
        return True
    return any(
        object_types.get(region.get("nearest_object_id")) == visual_object
        for region in annotation.get("text_regions", [])
        if isinstance(region, dict)
    )


def _visual_context_counts(
    occurrences: list[dict[str, Any]],
    annotations: list[dict[str, Any]],
    visual_object: str | None,
) -> dict[str, Any]:
    if not visual_object:
        return {
            "status": "unknown",
            "reason": "crib context does not specify a visual_object",
        }
    if not annotations:
        return {
            "status": "unknown",
            "reason": "no visual annotations were loaded",
        }

    by_folio = annotations_by_folio(annotations)
    annotated_with_context = 0
    annotated_without_context = 0
    unannotated = 0
    for occurrence in occurrences:
        annotation = by_folio.get(occurrence["folio"])
        if annotation is None:
            unannotated += 1
        elif _visual_annotation_has_object(annotation, visual_object):
            annotated_with_context += 1
        else:
            annotated_without_context += 1

    return {
        "status": "known",
        "visual_object": visual_object,
        "occurrences_on_annotated_folios_with_context": annotated_with_context,
        "occurrences_on_annotated_folios_without_context": annotated_without_context,
        "occurrences_on_unannotated_folios": unannotated,
    }


def _source_position_class(crib: dict[str, Any], occurrences: list[dict[str, Any]]) -> str | None:
    source = crib.get("source", {})
    source_locus = source.get("locus") if isinstance(source, dict) else None
    for occurrence in occurrences:
        if occurrence["locus"] != source_locus:
            continue
        if occurrence["line_initial"]:
            return "line_initial"
        if occurrence["line_final"]:
            return "line_final"
        return "internal"
    return None


def _position_counts(occurrences: list[dict[str, Any]]) -> dict[str, int]:
    counts = {
        "line_initial": 0,
        "line_final": 0,
        "internal": 0,
    }
    for occurrence in occurrences:
        if occurrence["line_initial"]:
            counts["line_initial"] += 1
        elif occurrence["line_final"]:
            counts["line_final"] += 1
        else:
            counts["internal"] += 1
    return counts


def _line_position_baseline(lines: Iterable[VoynichLine]) -> dict[str, float | int]:
    token_slots = 0
    initial_slots = 0
    final_slots = 0
    for line in lines:
        count = len(line.tokens)
        token_slots += count
        if count:
            initial_slots += 1
            final_slots += 1
    if token_slots == 0:
        return {
            "method": "line-position slot baseline",
            "token_slots": 0,
            "line_initial_rate": 0.0,
            "line_final_rate": 0.0,
        }
    return {
        "method": "line-position slot baseline",
        "token_slots": token_slots,
        "line_initial_rate": round(initial_slots / token_slots, 3),
        "line_final_rate": round(final_slots / token_slots, 3),
    }


def _same_token_sequence_cribs(
    crib: dict[str, Any],
    registry_cribs: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    token_sequence = crib_token_sequence(crib)
    crib_id = crib.get("crib_id")
    return [
        other
        for other in registry_cribs
        if other.get("crib_id") != crib_id
        and other.get("status") in ACTIVE_STATUSES
        and crib_token_sequence(other) == token_sequence
    ]


def _candidate_meanings(crib: dict[str, Any]) -> set[str]:
    return {
        candidate["meaning"]
        for candidate in crib.get("candidate_meanings", [])
        if isinstance(candidate, dict) and isinstance(candidate.get("meaning"), str)
    }


def _factor_from_ratio(in_count: int, out_count: int) -> float | None:
    known = in_count + out_count
    if known == 0:
        return None
    return round((in_count - out_count) / known, 3)


def _candidate_result(
    *,
    crib: dict[str, Any],
    candidate: dict[str, Any],
    occurrences: list[dict[str, Any]],
    related_forms: list[dict[str, Any]],
    section_counts: dict[str, int],
    visual_context_counts: dict[str, Any],
    position_counts: dict[str, int],
    source_position: str | None,
    same_token_cribs: list[dict[str, Any]],
    weights: dict[str, float] | None,
) -> dict[str, Any]:
    meaning = candidate["meaning"]
    context = crib.get("context", {})
    expected_section = context.get("section")
    visual_object = context.get("visual_object")
    supporting: list[dict[str, Any]] = []
    contradicting: list[dict[str, Any]] = []
    unknown: list[dict[str, Any]] = []

    total_occurrences = len(occurrences)
    coverage = 1.0 if total_occurrences else -1.0
    if total_occurrences:
        supporting.append(
            {
                "type": "coverage",
                "message": (
                    f"token sequence occurs {total_occurrences} time(s) "
                    "in the selected corpus"
                ),
            }
        )
    else:
        contradicting.append(
            {
                "type": "coverage",
                "message": "token sequence does not occur in the selected corpus",
            }
        )

    known_section_occurrences = sum(
        count for section, count in section_counts.items() if section != "unknown"
    )
    if expected_section and known_section_occurrences:
        in_section = section_counts.get(expected_section, 0)
        out_section = known_section_occurrences - in_section
        section_association = _factor_from_ratio(in_section, out_section)
        if in_section:
            supporting.append(
                {
                    "type": "section_association",
                    "message": (
                        f"{in_section} annotated occurrence(s) are in section "
                        f"{expected_section!r}"
                    ),
                }
            )
        if out_section:
            contradicting.append(
                {
                    "type": "section_association",
                    "message": (
                        f"{out_section} annotated occurrence(s) are outside section "
                        f"{expected_section!r}"
                    ),
                }
            )
    else:
        section_association = None
        unknown.append(
            {
                "type": "section_association",
                "message": (
                    "section association is unknown because matching visual "
                    "annotations are absent"
                ),
            }
        )

    if visual_context_counts["status"] != "known":
        visual_context_association = None
        unknown.append(
            {
                "type": "visual_context_association",
                "message": visual_context_counts["reason"],
            }
        )
    elif meaning != visual_object:
        visual_context_association = None
        unknown.append(
            {
                "type": "visual_context_association",
                "message": (
                    "the deterministic scorer only applies direct visual-object support "
                    "when candidate meaning equals context.visual_object"
                ),
            }
        )
    else:
        with_context = visual_context_counts["occurrences_on_annotated_folios_with_context"]
        without_context = visual_context_counts["occurrences_on_annotated_folios_without_context"]
        visual_context_association = _factor_from_ratio(with_context, without_context)
        if visual_context_association is None:
            unknown.append(
                {
                    "type": "visual_context_association",
                    "message": "no occurrences fall on annotated folios",
                }
            )
        else:
            if with_context:
                supporting.append(
                    {
                        "type": "visual_context_association",
                        "message": (
                            f"{with_context} annotated occurrence(s) are on "
                            f"folios with {visual_object!r}"
                        ),
                    }
                )
            if without_context:
                contradicting.append(
                    {
                        "type": "visual_context_association",
                        "message": (
                            f"{without_context} annotated occurrence(s) are on folios without "
                            f"{visual_object!r}"
                        ),
                    }
                )

    if source_position is None or not total_occurrences:
        positional_consistency = None
        unknown.append(
            {
                "type": "positional_consistency",
                "message": "source locus occurrence was not found in the selected corpus",
            }
        )
    else:
        same_position = position_counts[source_position]
        other_position = total_occurrences - same_position
        positional_consistency = _factor_from_ratio(same_position, other_position)
        supporting.append(
            {
                "type": "positional_consistency",
                "message": (
                    f"{same_position} occurrence(s) share the source position class "
                    f"{source_position!r}"
                ),
            }
        )
        if other_position:
            contradicting.append(
                {
                    "type": "positional_consistency",
                    "message": (
                        f"{other_position} occurrence(s) have a different position class "
                        f"than {source_position!r}"
                    ),
                }
            )

    if len(crib_token_sequence(crib)) != 1:
        morphological_consistency = None
        unknown.append(
            {
                "type": "morphological_consistency",
                "message": "edit-distance related forms are only calculated for one-token cribs",
            }
        )
    elif related_forms:
        related_occurrences = sum(item["count"] for item in related_forms)
        morphological_consistency = round(
            min(1.0, related_occurrences / max(total_occurrences, 1)),
            3,
        )
        supporting.append(
            {
                "type": "morphological_consistency",
                "message": f"{len(related_forms)} related token form(s) were observed",
            }
        )
    else:
        morphological_consistency = 0.0

    same_meaning = [
        other
        for other in same_token_cribs
        if meaning in _candidate_meanings(other)
    ]
    conflicting = [
        other
        for other in same_token_cribs
        if meaning not in _candidate_meanings(other)
    ]
    if same_meaning and not conflicting:
        cross_crib_consistency = 1.0
        supporting.append(
            {
                "type": "cross_crib_consistency",
                "message": (
                    f"{len(same_meaning)} active crib(s) share this token "
                    "and candidate meaning"
                ),
            }
        )
    elif conflicting:
        cross_crib_consistency = -1.0
        contradicting.append(
            {
                "type": "cross_crib_consistency",
                "message": (
                    f"{len(conflicting)} active crib(s) assign this token to "
                    "other candidate meanings"
                ),
            }
        )
    else:
        cross_crib_consistency = 0.0

    contradiction_penalty = -1.0 if conflicting else 0.0

    factors = {
        "section_association": section_association,
        "visual_context_association": visual_context_association,
        "positional_consistency": positional_consistency,
        "morphological_consistency": morphological_consistency,
        "cross_crib_consistency": cross_crib_consistency,
        "contradiction_penalty": contradiction_penalty,
        "coverage": coverage,
    }

    return {
        "meaning": meaning,
        "candidate_prior_weight": candidate["prior_weight"],
        "support_score": calculate_support_score(factors, weights=weights),
        "factors": factors,
        "supporting_evidence": supporting,
        "contradicting_evidence": contradicting,
        "unknown_evidence": unknown,
    }


def evaluate_crib(
    crib: dict[str, Any],
    corpus: Corpus,
    *,
    annotations: list[dict[str, Any]] | None = None,
    registry_cribs: list[dict[str, Any]] | None = None,
    weights: dict[str, float] | None = None,
    metadata_filter: dict[str, str] | None = None,
) -> dict[str, Any]:
    lines = corpus.select(metadata=metadata_filter) if metadata_filter else corpus.lines
    token_sequence = crib_token_sequence(crib)
    occurrences = _token_occurrences(lines, token_sequence)
    annotations = annotations or []
    registry_cribs = registry_cribs or []
    context = crib.get("context", {})

    related_forms = _related_forms(lines, token_sequence)
    section_counts = _section_distribution(occurrences, annotations)
    visual_counts = _visual_context_counts(
        occurrences,
        annotations,
        context.get("visual_object") if isinstance(context, dict) else None,
    )
    position_counts = _position_counts(occurrences)
    source_position = _source_position_class(crib, occurrences)
    same_token_cribs = _same_token_sequence_cribs(crib, registry_cribs)

    candidate_results = [
        _candidate_result(
            crib=crib,
            candidate=candidate,
            occurrences=occurrences,
            related_forms=related_forms,
            section_counts=section_counts,
            visual_context_counts=visual_counts,
            position_counts=position_counts,
            source_position=source_position,
            same_token_cribs=same_token_cribs,
            weights=weights,
        )
        for candidate in crib["candidate_meanings"]
    ]

    return {
        "crib_id": crib["crib_id"],
        "status": crib["status"],
        "token_sequence": list(token_sequence),
        "token": " ".join(token_sequence),
        "source": crib["source"],
        "filters": {
            "metadata": metadata_filter,
        },
        "occurrence_analysis": {
            "total_occurrences": len(occurrences),
            "occurrences": [
                {
                    "folio": occurrence["folio"],
                    "locus": occurrence["locus"],
                    "position": occurrence["position"],
                    "line_initial": occurrence["line_initial"],
                    "line_final": occurrence["line_final"],
                }
                for occurrence in occurrences
            ],
            "by_currier_language": _distribution_by_page_metadata(corpus, occurrences, "L"),
            "by_hand": _distribution_by_page_metadata(corpus, occurrences, "H"),
            "by_section": section_counts,
            "line_position_counts": position_counts,
            "nearby_tokens": _nearby_tokens(occurrences),
            "related_token_forms": related_forms,
            "visual_context": visual_counts,
        },
        "baselines": {
            "line_position_null": _line_position_baseline(lines),
        },
        "candidate_results": candidate_results,
        "scoring": {
            "formula": SCORING_FORMULA,
            "weights": weights,
        },
    }


def compare_crib_candidates(
    crib: dict[str, Any],
    corpus: Corpus,
    *,
    annotations: list[dict[str, Any]] | None = None,
    registry_cribs: list[dict[str, Any]] | None = None,
    weights: dict[str, float] | None = None,
    metadata_filter: dict[str, str] | None = None,
) -> dict[str, Any]:
    evaluation = evaluate_crib(
        crib,
        corpus,
        annotations=annotations,
        registry_cribs=registry_cribs,
        weights=weights,
        metadata_filter=metadata_filter,
    )
    return {
        "crib_id": evaluation["crib_id"],
        "token": evaluation["token"],
        "comparison": compare_candidate_results(evaluation["candidate_results"]),
        "candidate_results": evaluation["candidate_results"],
    }
