from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


class YamlInputError(ValueError):
    def __init__(self, path: Path, message: str) -> None:
        super().__init__(f"{path}: {message}")
        self.path = path
        self.message = message


def load_yaml_mapping(path: str | Path) -> dict[str, Any]:
    source_path = Path(path)
    try:
        text = source_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise YamlInputError(source_path, str(exc)) from exc

    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise YamlInputError(source_path, f"invalid YAML: {exc}") from exc

    if data is None:
        return {}
    if not isinstance(data, dict):
        raise YamlInputError(source_path, "top-level YAML document must be a mapping")
    return data


def yaml_files(path: str | Path) -> list[Path]:
    source_path = Path(path)
    if source_path.is_file():
        if source_path.suffix.lower() not in {".yaml", ".yml"}:
            raise YamlInputError(source_path, "expected a .yaml or .yml file")
        return [source_path]
    if source_path.is_dir():
        return sorted(
            candidate
            for candidate in source_path.rglob("*")
            if candidate.is_file() and candidate.suffix.lower() in {".yaml", ".yml"}
        )
    raise YamlInputError(source_path, "path does not exist")
