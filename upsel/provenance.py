"""Reproducibility manifests for UPSEL command-line runs."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
from pathlib import Path
import platform
import sys
from typing import Any, Mapping

from . import __version__


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_run_manifest(
    *,
    model_path: Path,
    command: str,
    result_content: str,
    output_path: Path | None,
    output_format: str,
    parameters: Mapping[str, Any],
) -> dict[str, Any]:
    """Build a privacy-conscious manifest for a validated model run.

    Only basenames are recorded, not absolute filesystem paths or model
    contents. Hashes identify the exact inputs and outputs without copying
    potentially sensitive model data into an audit record.
    """
    if command not in {"evaluate", "sensitivity", "frontier"}:
        raise ValueError("manifest command must be evaluate, sensitivity, or frontier.")
    if output_format not in {"json", "csv"}:
        raise ValueError("manifest output format must be json or csv.")
    if not model_path.is_file():
        raise ValueError("manifest model path must identify a regular file.")

    return {
        "manifest_version": "1.0",
        "application": {"name": "UPSEL", "version": __version__},
        "command": command,
        "executed_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "model": {
            "file_name": model_path.name,
            "sha256": _sha256_file(model_path),
        },
        "result": {
            "file_name": output_path.name if output_path is not None else None,
            "destination": "file" if output_path is not None else "stdout",
            "format": output_format,
            "sha256": hashlib.sha256(result_content.encode("utf-8")).hexdigest(),
        },
        "runtime": {
            "python_implementation": platform.python_implementation(),
            "python_version": platform.python_version(),
            "platform": sys.platform,
        },
        "parameters": dict(parameters),
        "limitations": [
            "The manifest records execution provenance; it does not prove that model assumptions are valid or source data are accurate.",
            "The model and result are identified by SHA-256 hashes. Their contents are not embedded in the manifest.",
            "The manifest does not sign results or authenticate the identity of the analyst who ran the command.",
        ],
    }
