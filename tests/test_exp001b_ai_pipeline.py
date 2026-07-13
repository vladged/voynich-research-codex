import json
from pathlib import Path

from jsonschema import Draft202012Validator

from scripts.reconcile_exp001b_ai_reviews import reconcile_record
from scripts.run_exp001b_ai_review import FORBIDDEN_METADATA_FIELDS, neutral_context, select_rows, load_blinded_rows
from voynich_research.ai_visual_review import GUARDRAIL, audit_record, load_schema


ROOT = Path("experiments/EXP-001B-AI")
SCHEMA = load_schema(ROOT / "ai_visual_review.schema.json")
PROMPT = (ROOT / "prompt_version_001.md").read_text(encoding="utf-8")


def valid_record() -> dict:
    return {
        "review_id": "R001", "folio": "f1r", "side": "recto",
        "image_locator": "data/derived/pilot_botanical_alignment/f1r.png",
        "reviewer_model": "test-vision-model", "prompt_version": "001",
        "review_status": "reviewed", "illustration_class": ["text_only"],
        "object_types": [], "text_region_count": 1, "label_count": 0,
        "running_text_count": 10, "folio_identity_confidence": 0.8,
        "image_source_confidence": 0.8, "illustration_class_confidence": 0.8,
        "object_types_confidence": 0.8, "text_regions_confidence": 0.7,
        "visible_region_summary": "Several horizontal glyph-like baselines are visible.",
        "plant_identification_guardrail": GUARDRAIL, "ambiguity_notes": "",
        "prohibited_inference_check": True,
        "raw_model_response_path": "experiments/EXP-001B-AI/raw_responses/R001.json",
    }


def test_ai_review_schema_and_valid_example() -> None:
    Draft202012Validator.check_schema(SCHEMA)
    assert list(Draft202012Validator(SCHEMA).iter_errors(valid_record())) == []


def test_prompt_contains_rubric_and_prohibited_inference_guardrails() -> None:
    required = [
        "plant_like", "root_like", "leaf_like", "flower_like", "container_like",
        "star_like", "circular_diagram", "human_figure_like", "tube_like",
        "text_only", "unknown", "species", "function", "meaning", "language",
        "origin", "provenance", "historical transmission", "decipherment",
        "no such plant exists on Earth", GUARDRAIL,
    ]
    assert all(term.lower() in PROMPT.lower() for term in required)


def test_blinded_rows_and_neutral_prompt_context_expose_no_imported_metadata() -> None:
    rows = load_blinded_rows()
    assert len(select_rows(rows, review_id=None, herbal_only=True, limit=None)) == 12
    context = neutral_context(rows[0], "test-model", Path("experiments/EXP-001B-AI/raw_responses/test.json"))
    assert FORBIDDEN_METADATA_FIELDS.isdisjoint(context)
    serialized = json.dumps(context).lower()
    assert all(f'"{field.lower()}"' not in serialized for field in FORBIDDEN_METADATA_FIELDS)


def test_invalid_classes_and_text_only_combination_are_rejected() -> None:
    invalid = valid_record()
    invalid["illustration_class"] = ["text_only", "plant_like"]
    invalid["object_types"] = ["vessel"]
    errors = audit_record(invalid, SCHEMA)
    assert any("non-allowed classes" in error for error in errors)
    assert any("text_only cannot be combined" in error for error in errors)


def test_duplicate_classes_are_rejected_by_local_audit() -> None:
    invalid = valid_record()
    invalid["illustration_class"] = ["text_only", "text_only"]
    assert any("illustration_class values must be unique" in error for error in audit_record(invalid, SCHEMA))


def test_reviewed_rows_require_counts_and_confidence_values() -> None:
    invalid = valid_record()
    invalid["label_count"] = None
    invalid["text_regions_confidence"] = None
    errors = audit_record(invalid, SCHEMA)
    assert any("label_count" in error for error in errors)
    assert any("text_regions_confidence" in error for error in errors)


def test_species_identification_wording_is_rejected() -> None:
    for wording in ("This plant is a sunflower.", "The drawing depicts Rosa canina.", "This is probably a lily.", "No such plant exists on Earth."):
        invalid = valid_record()
        invalid["visible_region_summary"] = wording
        assert audit_record(invalid, SCHEMA), wording


def test_origin_function_language_meaning_and_decipherment_claims_are_rejected() -> None:
    claims = (
        "This is from Italy.", "It was used for medicine.", "The label probably means water.",
        "The language is Latin.", "This decipherment is convincing.", "The form functions as a container.",
    )
    for claim in claims:
        invalid = valid_record()
        invalid["visible_region_summary"] = claim
        assert audit_record(invalid, SCHEMA), claim


def test_high_confidence_with_ambiguity_is_flagged() -> None:
    invalid = valid_record()
    invalid["ambiguity_notes"] = "Two direct counts are plausible."
    invalid["text_regions_confidence"] = 0.95
    assert any("high confidence above 0.9" in error for error in audit_record(invalid, SCHEMA))


def test_reconciled_rows_preserve_skeptic_disagreements() -> None:
    skeptic = {
        "over_interpretation": "true", "species_guessing": "false",
        "object_function_guessing": "false", "text_meaning_guessing": "false",
        "origin_provenance_guessing": "false", "counting_uncertainty": "true",
        "non_allowed_classes": "false", "excessive_confidence": "true",
        "recommended_confidence_ceiling": "0.5",
        "disagreement_notes": "Counts may merge two visible regions.",
    }
    result = reconcile_record(valid_record(), skeptic)
    assert result["review_status"] == "conflict"
    assert result["reconciliation_status"] == "conflict_preserved"
    assert "over_interpretation" in result["skeptic_disagreement_notes"]
    assert "counting_uncertainty" in result["skeptic_disagreement_notes"]
    assert "Counts may merge" in result["skeptic_disagreement_notes"]
    assert all(result[field] <= 0.5 for field in (
        "folio_identity_confidence", "image_source_confidence",
        "illustration_class_confidence", "object_types_confidence", "text_regions_confidence",
    ))
