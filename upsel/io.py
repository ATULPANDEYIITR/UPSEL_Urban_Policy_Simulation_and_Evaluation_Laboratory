"""Input and output helpers for UPSEL."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .model import ModelValidationError, PolicyModel, model_from_dict


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ModelValidationError(f"Duplicate JSON object key: '{key}'.")
        result[key] = value
    return result


def load_model(path: str | Path) -> PolicyModel:
    """Load and validate a UTF-8 JSON policy model."""
    source = Path(path)
    try:
        with source.open("r", encoding="utf-8") as stream:
            payload: Any = json.load(stream, object_pairs_hook=_unique_object)
    except json.JSONDecodeError as exc:
        raise ModelValidationError(
            f"Invalid JSON in '{source}': line {exc.lineno}, column {exc.colno}: {exc.msg}"
        ) from exc
    except UnicodeDecodeError as exc:
        raise ModelValidationError(f"'{source}' must be UTF-8 encoded.") from exc
    return model_from_dict(payload)
