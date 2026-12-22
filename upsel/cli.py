"""Command-line interface for validating and evaluating policy models."""

from __future__ import annotations

import argparse
import csv
import io
import json
from pathlib import Path
import sys
from typing import Any, Sequence

from . import __version__
from .engine import evaluate_model
from .io import load_model
from .model import ModelValidationError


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
    return parser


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
            "name": scenario["name"],
            "annual_cost_million": scenario["annual_cost_million"],
            "within_budget": str(scenario["within_budget"]).lower(),
            "baseline_composite_score": result["baseline_composite_score"],
            "composite_score": scenario["composite_score"],
            "score_change": scenario["score_change"],
            "score_change_per_million": (
                "" if scenario["score_change_per_million"] is None
                else scenario["score_change_per_million"]
            ),
            "recommended": str(scenario["name"] == result["recommended_scenario"]).lower(),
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

        result = evaluate_model(model)
        rendered = _render(result, args.format)
        if args.output is None:
            sys.stdout.write(rendered)
        else:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(rendered, encoding="utf-8", newline="")
        return 0
    except (ModelValidationError, OSError, TypeError, ValueError) as exc:
        print(f"upsel: error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
