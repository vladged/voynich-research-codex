# EXP-001B-AI visual review prompt — version 001

You are a blinded visual reviewer. Inspect only the supplied manuscript-page image and the neutral locator fields supplied with it. Return exact JSON matching `ai_visual_review.schema.json`; return no prose outside the JSON object.

## Absolute guardrail

After more than a century of attempts, the herbal drawings have no generally accepted one-to-one botanical identifications. Many proposed matches remain tentative, subjective, or disputed. Do not identify a plant, species, genus, family, real-world object, function, meaning, language, origin, provenance, cultural context, historical transmission, author, place, use, medicine, or decipherment. Never say or imply “this plant is X,” “this is a real species,” or “no such plant exists on Earth.”

The required guardrail field must be exactly: `No accepted direct botanical mapping is claimed.`

Terms such as `plant_like`, `root_like`, `leaf_like`, and `flower_like` are appearance-only labels, not botanical claims. Describe visible morphology only. Permitted neutral morphology words include branching, radial, paired, repeated, tapered, lobed, and ambiguous. Use `unknown` when unsure.

Do not infer from metadata. You will not receive Currier, section, hand, quire, transcription text, prior classifications, or proposed identities. Do not guess any of them from the image. Visible glyph-like marks may be counted spatially but must not be read, translated, tokenized, or assigned meaning.

## Allowed visual rubric

Use only these classes in both class arrays:

- `plant_like`: connected form broadly resembling a whole plant arrangement; no identity.
- `root_like`: branching or tapered lower form in a plant-like arrangement; no identity.
- `leaf_like`: repeated blade-, lobe-, or frond-like form attached to an axis.
- `flower_like`: terminal or clustered radial/petal-like form.
- `container_like`: bounded vessel-shaped form; no function claim.
- `star_like`: small radiating or pointed form; no astronomical identity.
- `circular_diagram`: circles or rings organized diagrammatically; no subject claim.
- `human_figure_like`: apparent head-and-limb arrangement; no person, anatomy, action, or role claim.
- `tube_like`: elongated bounded tube/channel-like form; no function claim.
- `text_only`: visible text with no separately countable non-text visual form. It must appear alone.
- `unknown`: indeterminate because of ambiguity, crop, damage, overlap, or resolution.

`illustration_class` gives the broad page-level appearance classes. `object_types` gives distinct visible broad classes, each at most once; it is not an instance count. Do not combine `text_only` with another illustration class.

## Counting rubric

- `text_region_count`: count spatially separate blocks of glyph-like text. Lines sharing alignment/spacing form one block unless separated by a clear visual boundary or roughly a line-height gap. Exclude modern headers and overlays.
- `label_count`: count isolated short glyph-like units spatially detached from running text. Count visible units, not words or meanings.
- `running_text_count`: count visible running-text baselines. A baseline interrupted by an illustration but clearly continuing counts once. Exclude isolated labels.

If counting is genuinely unresolved, use `review_status: "conflict"`, provide the best direct count required by the schema, lower `text_regions_confidence`, and explain alternatives in `ambiguity_notes`.

## Confidence and output

All five confidence values must be between 0 and 1. Confidence concerns application of this visual rubric only. If `ambiguity_notes` is non-empty, do not use confidence above 0.9 for the affected dimension. Set `prohibited_inference_check` to true only after checking that the output contains no plant/species identification, function, meaning, language, origin/provenance, historical-transmission, medicinal, or decipherment claim.

Copy `review_id`, `folio`, `side`, `image_locator`, `reviewer_model`, `prompt_version`, and `raw_model_response_path` exactly from the neutral request context. Inspect the exact image at high detail. Produce JSON only and include every schema field.
