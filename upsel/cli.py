"""Command-line interface for validating and evaluating policy models."""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from typing import Any, Sequence

from . import __version__
from .engine import evaluate_model
from .io import load_model
from .model import ModelValidationError
from .frontier import analyze_pareto_frontier
from .provenance import build_run_manifest
from .sensitivity import analyze_weight_sensitivity


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="upsel",
        description="Validate and compare transparent urban policy scenarios.",
    )
    parser.add_argument("--version", action="version", version=f"UPSEL {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    validate = commands.add_parser("validate", help="validate a JSON policy model")
    validate.add_argument("model", type=Path, help="path to the JSON model")

    evaluate = commands.add_parser("evaluate", help="evaluate and rank policy scenarios")
    evaluate.add_argument("model", type=Path, help="path to the JSON model")
    evaluate.add_argument("--format", choices=("json", "csv"), default="json")
    evaluate.add_argument(
        "--output", type=Path, help="output file; omit to write to standard output"
    )
    evaluate.add_argument(
        "--manifest", type=Path, help="optional JSON provenance manifest path"
    )

    sensitivity = commands.add_parser(
        "sensitivity",
        help="measure ranking stability when indicator weights are perturbed",
    )
    sensitivity.add_argument("model", type=Path, help="path to the JSON model")
    sensitivity.add_argument(
        "--iterations", type=int, default=1_000,
        help="number of weight samples (1-100000; default: 1000)",
    )
    sensitivity.add_argument(
        "--seed", type=int, default=42,
        help="integer random seed for repeatable sampling (default: 42)",
    )
    sensitivity.add_argument(
        "--concentration", type=float, default=100.0,
        help="weight-stability concentration; larger values perturb weights less",
    )
    sensitivity.add_argument(
        "--output", type=Path,
        help="JSON output file; omit to write to standard output",
    )
    sensitivity.add_argument(
        "--manifest", type=Path, help="optional JSON provenance manifest path"
    )

    frontier = commands.add_parser(
        "frontier",
        help="identify non-dominated scenarios across cost and score improvement",
    )
    frontier.add_argument("model", type=Path, help="path to the JSON model")
    frontier.add_argument(
        "--output", type=Path, help="JSON output file; omit to write to standard output"
    )
    frontier.add_argument(
        "--manifest", type=Path, help="optional JSON provenance manifest path"
    )
    return parser


def _spreadsheet_safe_text(value: str) -> str:
    """Neutralize formula-leading text before exporting values to spreadsheets."""
    if re.match(r"^[\s]*[=+\-@]", value):
        return "'" + value
    return value


def _write_atomically(path: Path, content: str) -> None:
    """Replace an output file atomically so failed writes do not leave partial results."""
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=path.parent
    )
    temporary_path = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary_path, path)
    except Exception:
        try:
            temporary_path.unlink(missing_ok=True)
        finally:
            raise


def _csv_output(result: dict[str, Any]) -> str:
    buffer = io.StringIO(newline="")
    fields = (
        "rank", "name", "annual_cost_million", "within_budget",
        "baseline_composite_score", "composite_score", "score_change",
        "score_change_per_million", "recommended",
    )
    writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for rank, scenario in enumerate(result["scenarios"], start=1):
        writer.writerow({
            "rank": rank,
            "name": _spreadsheet_safe_text(scenario["name"]),
            "annual_cost_million": scenario["annual_cost_million"],
            "within_budget": str(scenario["within_budget"]).lower(),
            "baseline_composite_score": result["baseline_composite_score"],
            "composite_score": scenario["composite_score"],
            "score_change": scenario["score_change"],
            "score_change_per_million": (
                "" if scenario["score_change_per_million"] is None
                else scenario["score_change_per_million"]
            ),
            "recommended": str(
                scenario["name"] == result["recommended_scenario"]
            ).lower(),
        })
    return buffer.getvalue()


def _render(result: dict[str, Any], output_format: str) -> str:
    if output_format == "csv":
        return _csv_output(result)
    return json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        model = load_model(args.model)
        if args.command == "validate":
            print(
                f"Valid policy model: {model.city} "
                f"({len(model.indicators)} indicators, {len(model.scenarios)} scenarios)."
            )
            return 0

        if args.output is not None and args.output.resolve() == args.model.resolve():
            raise ModelValidationError("output path must not overwrite the input model.")

        if args.manifest is not None:
            if args.manifest.resolve() == args.model.resolve():
                raise ModelValidationError("manifest path must not overwrite the input model.")
            if args.output is not None and args.manifest.resolve() == args.output.resolve():
                raise ModelValidationError(
                    "manifest path must be different from the result output path."
                )

        if args.command == "frontier":
            result = analyze_pareto_frontier(model)
            rendered = _render(result, "json")
        elif args.command == "sensitivity":
            result = analyze_weight_sensitivity(
                model,
                iterations=args.iterations,
                seed=args.seed,
                concentration=args.concentration,
            )
            rendered = _render(result, "json")
        else:
            result = evaluate_model(model)
            rendered = _render(result, args.format)

        if args.output is None:
            sys.stdout.write(rendered)
        else:
            _write_atomically(args.output, rendered)

        if args.manifest is not None:
            if args.command == "sensitivity":
                command_parameters = {
                    "iterations": args.iterations,
                    "seed": args.seed,
                    "concentration": args.concentration,
                }
            elif args.command == "evaluate":
                command_parameters = {"format": args.format}
            else:
                command_parameters = {}
            manifest = build_run_manifest(
                model_path=args.model,
                command=args.command,
                result_content=rendered,
                output_path=args.output,
                output_format="json" if args.command in {"sensitivity", "frontier"} else args.format,
                parameters=command_parameters,
            )
            _write_atomically(args.manifest, _render(manifest, "json"))
        return 0
    except (ModelValidationError, OSError, TypeError, ValueError) as exc:
        print(f"upsel: error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
