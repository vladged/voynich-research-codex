from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from .analysis import (
    conditional_glyph_entropy,
    find_occurrences,
    glyph_entropy,
    glyph_frequencies,
    token_neighbors,
    word_frequencies,
)
from .constraints import compare_crib_candidates, evaluate_crib
from .corpus import Corpus
from .cribs import (
    CribValidationError,
    load_crib,
    load_crib_registry,
    validate_crib_file,
    validate_crib_registry,
)
from .cribs import (
    list_cribs as list_crib_registry,
)
from .provenance import ivtff_provenance
from .folio_image_metadata import (
    analyze_folio_image_metadata,
    create_csv_template,
    load_folio_image_metadata,
    shuffled_labels_within_section,
    validate_folio_image_metadata,
)
from .settings import corpus_path
from .visual_annotations import (
    VisualAnnotationValidationError,
    load_visual_annotations,
    validate_visual_annotation_file,
    validate_visual_annotation_registry,
)

app = typer.Typer(
    no_args_is_help=True,
    help="Deterministic Voynich corpus analysis.",
)
crib_app = typer.Typer(no_args_is_help=True, help="Validate and evaluate crib hypotheses.")
visual_app = typer.Typer(no_args_is_help=True, help="Validate human-reviewed visual annotations.")
folio_metadata_app = typer.Typer(no_args_is_help=True, help="Create, validate, and analyze folio image metadata.")

DEFAULT_CRIB_DIR = Path("hypotheses/cribs")
DEFAULT_VISUAL_ANNOTATION_DIR = Path("data/annotations/visual")

PathOption = Annotated[
    Path | None,
    typer.Option("--path", help="IVTFF file. Overrides VOYNICH_IVTFF_PATH."),
]


def _load(path: Path | None) -> Corpus:
    return Corpus.from_path(corpus_path(path))


def _print(payload: object) -> None:
    typer.echo(json.dumps(payload, indent=2, ensure_ascii=False))


def _metadata_filter(metadata_key: str | None, metadata_value: str | None) -> dict[str, str] | None:
    if metadata_key is None and metadata_value is None:
        return None
    if metadata_key is None or metadata_value is None:
        raise typer.BadParameter("--metadata-key and --metadata-value must be used together")
    return {metadata_key: metadata_value}


def _optional_annotations(path: Path) -> list[dict[str, object]]:
    if not path.exists():
        return []
    return load_visual_annotations(path)


def _optional_registry(path: Path) -> list[dict[str, object]]:
    if not path.exists():
        return []
    return load_crib_registry(path)


@app.command()
def provenance(path: PathOption = None) -> None:
    _print(ivtff_provenance(corpus_path(path)))


@app.command()
def summary(path: PathOption = None) -> None:
    _print(_load(path).summary())


@app.command("top-words")
def top_words(
    limit: Annotated[int, typer.Option(min=1, max=1000)] = 25,
    folio: str | None = None,
    path: PathOption = None,
) -> None:
    corpus = _load(path)
    _print(word_frequencies(corpus.select(folio=folio), limit=limit))


@app.command("top-glyphs")
def top_glyphs(
    limit: Annotated[int, typer.Option(min=1, max=1000)] = 25,
    folio: str | None = None,
    path: PathOption = None,
) -> None:
    corpus = _load(path)
    _print(glyph_frequencies(corpus.select(folio=folio), limit=limit))


@app.command()
def find(
    token: str,
    limit: Annotated[int, typer.Option(min=1, max=10000)] = 100,
    path: PathOption = None,
) -> None:
    corpus = _load(path)
    _print(find_occurrences(corpus.lines, token, limit=limit))


@app.command()
def neighbors(
    token: str,
    window: Annotated[int, typer.Option(min=1, max=10)] = 1,
    limit: Annotated[int, typer.Option(min=1, max=1000)] = 25,
    path: PathOption = None,
) -> None:
    corpus = _load(path)
    _print(token_neighbors(corpus.lines, token, window=window, limit=limit))


@app.command()
def folio(
    folio: str,
    path: PathOption = None,
) -> None:
    _print(_load(path).folio_payload(folio))


@app.command()
def entropy(
    folio: str | None = None,
    path: PathOption = None,
) -> None:
    corpus = _load(path)
    lines = corpus.select(folio=folio)
    _print(
        {
            "folio": folio,
            "glyph_entropy_bits": glyph_entropy(lines),
            "conditional_glyph_entropy_bits": conditional_glyph_entropy(lines),
            "method": "Basic EVA tokens, transitions only within token boundaries",
        }
    )


@crib_app.command("validate")
def crib_validate(crib_path: Path) -> None:
    result = (
        validate_crib_registry(crib_path)
        if crib_path.is_dir()
        else validate_crib_file(crib_path)
    )
    _print(result)
    if not result["valid"]:
        raise typer.Exit(1)


@crib_app.command("list")
def crib_list(
    registry_dir: Annotated[
        Path,
        typer.Option("--registry-dir", help="Directory containing crib YAML files."),
    ] = DEFAULT_CRIB_DIR,
) -> None:
    result = list_crib_registry(registry_dir)
    _print(result)
    if not result["valid"]:
        raise typer.Exit(1)


@crib_app.command("evaluate")
def crib_evaluate(
    crib_path: Path,
    path: PathOption = None,
    annotations_dir: Annotated[
        Path,
        typer.Option(
            "--annotations-dir",
            help="Directory containing visual annotation YAML files.",
        ),
    ] = DEFAULT_VISUAL_ANNOTATION_DIR,
    registry_dir: Annotated[
        Path,
        typer.Option(
            "--registry-dir",
            help="Directory containing crib YAML files for contradiction checks.",
        ),
    ] = DEFAULT_CRIB_DIR,
    metadata_key: str | None = None,
    metadata_value: str | None = None,
) -> None:
    try:
        crib = load_crib(crib_path)
        corpus = _load(path)
        result = evaluate_crib(
            crib,
            corpus,
            annotations=_optional_annotations(annotations_dir),
            registry_cribs=_optional_registry(registry_dir),
            metadata_filter=_metadata_filter(metadata_key, metadata_value),
        )
    except (CribValidationError, VisualAnnotationValidationError, ValueError) as exc:
        _print({"valid": False, "errors": [str(exc)]})
        raise typer.Exit(1) from exc
    _print(result)


@crib_app.command("compare")
def crib_compare(
    crib_path: Path,
    path: PathOption = None,
    annotations_dir: Annotated[
        Path,
        typer.Option(
            "--annotations-dir",
            help="Directory containing visual annotation YAML files.",
        ),
    ] = DEFAULT_VISUAL_ANNOTATION_DIR,
    registry_dir: Annotated[
        Path,
        typer.Option(
            "--registry-dir",
            help="Directory containing crib YAML files for contradiction checks.",
        ),
    ] = DEFAULT_CRIB_DIR,
    metadata_key: str | None = None,
    metadata_value: str | None = None,
) -> None:
    try:
        crib = load_crib(crib_path)
        corpus = _load(path)
        result = compare_crib_candidates(
            crib,
            corpus,
            annotations=_optional_annotations(annotations_dir),
            registry_cribs=_optional_registry(registry_dir),
            metadata_filter=_metadata_filter(metadata_key, metadata_value),
        )
    except (CribValidationError, VisualAnnotationValidationError, ValueError) as exc:
        _print({"valid": False, "errors": [str(exc)]})
        raise typer.Exit(1) from exc
    _print(result)


@visual_app.command("validate")
def visual_validate(annotation_path: Path) -> None:
    result = (
        validate_visual_annotation_registry(annotation_path)
        if annotation_path.is_dir()
        else validate_visual_annotation_file(annotation_path)
    )
    _print(result)
    if not result["valid"]:
        raise typer.Exit(1)


@folio_metadata_app.command("create-template")
def folio_metadata_create_template(output: Path, overwrite: bool = False) -> None:
    try:
        created = create_csv_template(output, overwrite=overwrite)
    except (OSError, ValueError) as exc:
        _print({"created": False, "errors": [str(exc)]})
        raise typer.Exit(1) from exc
    _print({"created": True, "path": str(created)})


@folio_metadata_app.command("validate")
def folio_metadata_validate(metadata_path: Path, schema_path: Path = Path("schemas/folio_image_metadata.schema.json")) -> None:
    result = validate_folio_image_metadata(metadata_path, schema_path)
    _print(result)
    if not result["valid"]:
        raise typer.Exit(1)


@folio_metadata_app.command("analyze")
def folio_metadata_analyze(
    metadata_path: Path,
    output: Path | None = None,
    controls_output: Path | None = None,
    permutations: Annotated[int, typer.Option(min=1, max=100000)] = 1000,
    seed: int = 20260711,
) -> None:
    validation = validate_folio_image_metadata(metadata_path)
    if not validation["valid"]:
        _print(validation)
        raise typer.Exit(1)
    records = load_folio_image_metadata(metadata_path)
    result = analyze_folio_image_metadata(records)
    controls = shuffled_labels_within_section(records, permutations=permutations, seed=seed)
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if controls_output:
        controls_output.parent.mkdir(parents=True, exist_ok=True)
        controls_output.write_text(json.dumps(controls, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    _print({"analysis": result, "controls": controls, "output": str(output) if output else None, "controls_output": str(controls_output) if controls_output else None})


app.add_typer(crib_app, name="crib")
app.add_typer(visual_app, name="visual")
app.add_typer(folio_metadata_app, name="folio-metadata")


if __name__ == "__main__":
    app()
