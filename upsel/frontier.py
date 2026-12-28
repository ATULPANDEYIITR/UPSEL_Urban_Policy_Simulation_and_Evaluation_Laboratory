"""Pareto frontier analysis for scenario cost and score improvement."""

from __future__ import annotations

import math
from typing import Any

from .model import PolicyModel


def _normalized_value(value: float, direction: str) -> float:
    return 100.0 - value if direction == "lower_is_better" else value


def _scenario_deltas(model: PolicyModel) -> dict[str, float]:
    baseline = math.fsum(
        _normalized_value(model.baseline[indicator.name], indicator.direction)
        * indicator.weight
        for indicator in model.indicators
    )
    deltas: dict[str, float] = {}
    for scenario in model.scenarios:
        score = math.fsum(
            _normalized_value(
                min(
                    100.0,
                    max(
                        0.0,
                        model.baseline[indicator.name]
                        + scenario.effects.get(indicator.name, 0.0),
                    ),
                ),
                indicator.direction,
            )
            * indicator.weight
            for indicator in model.indicators
        )
        deltas[scenario.name] = score - baseline
    return deltas


def _dominators(
    candidate: dict[str, Any],
    alternatives: list[dict[str, Any]],
) -> list[str]:
    """Return alternatives no worse in both objectives and strictly better in one."""
    names: list[str] = []
    for other in alternatives:
        if other["name"] == candidate["name"]:
            continue
        cost_no_worse = other["annual_cost_million"] <= candidate["annual_cost_million"]
        score_no_worse = other["_raw_score_change"] >= candidate["_raw_score_change"]
        strictly_better = (
            other["annual_cost_million"] < candidate["annual_cost_million"]
            or other["_raw_score_change"] > candidate["_raw_score_change"]
        )
        if cost_no_worse and score_no_worse and strictly_better:
            names.append(other["name"])
    return sorted(names, key=str.casefold)


def analyze_pareto_frontier(model: PolicyModel) -> dict[str, Any]:
    """Identify non-dominated scenarios across cost and score improvement.

    Lower annual cost and higher composite-score improvement are preferred.
    Budget feasibility is reported separately. Equal points do not dominate
    one another because neither is strictly better on either objective.
    """
    deltas = _scenario_deltas(model)
    scenarios: list[dict[str, Any]] = []
    for scenario in model.scenarios:
        scenarios.append({
            "name": scenario.name,
            "annual_cost_million": scenario.annual_cost_million,
            "within_budget": scenario.annual_cost_million <= model.budget_million,
            "score_change": round(deltas[scenario.name], 6),
            "_raw_score_change": deltas[scenario.name],
        })

    budget_candidates = [
        item for item in scenarios if item["within_budget"]
    ]
    summaries: list[dict[str, Any]] = []
    overall_frontier: list[str] = []
    budget_frontier: list[str] = []
    for item in scenarios:
        dominated_by = _dominators(item, scenarios)
        budget_dominated_by = (
            _dominators(item, budget_candidates)
            if item["within_budget"]
            else []
        )
        is_overall = not dominated_by
        is_budget = item["within_budget"] and not budget_dominated_by
        if is_overall:
            overall_frontier.append(item["name"])
        if is_budget:
            budget_frontier.append(item["name"])
        summaries.append({
            "name": item["name"],
            "annual_cost_million": round(item["annual_cost_million"], 6),
            "within_budget": item["within_budget"],
            "score_change": item["score_change"],
            "overall_frontier": is_overall,
            "budget_feasible_frontier": is_budget,
            "dominated_by": dominated_by,
            "budget_feasible_dominated_by": budget_dominated_by,
        })

    summaries.sort(key=lambda item: (
        item["annual_cost_million"],
        -item["score_change"],
        item["name"].casefold(),
    ))
    overall_frontier.sort(key=lambda name: (
        next(x["annual_cost_million"] for x in summaries if x["name"] == name),
        -next(x["score_change"] for x in summaries if x["name"] == name),
        name.casefold(),
    ))
    budget_frontier.sort(key=lambda name: (
        next(x["annual_cost_million"] for x in summaries if x["name"] == name),
        -next(x["score_change"] for x in summaries if x["name"] == name),
        name.casefold(),
    ))

    return {
        "analysis": "pareto_cost_score_frontier",
        "schema_version": "1.0",
        "city": model.city,
        "budget_million": round(model.budget_million, 6),
        "objectives": {
            "annual_cost_million": "minimize",
            "composite_score_change": "maximize",
        },
        "overall_frontier": overall_frontier,
        "budget_feasible_frontier": budget_frontier,
        "scenarios": summaries,
        "interpretation": (
            "A scenario is on a frontier when no other scenario is both no "
            "more expensive and no worse in score improvement, with at least "
            "one strict advantage. The budget-feasible frontier compares only "
            "scenarios at or below the configured budget."
        ),
        "limitations": [
            "The frontier compares individual scenarios; it does not imply that policy options can be combined.",
            "Costs and score changes use the supplied model assumptions and are not observed outcomes or monetary benefits.",
            "The analysis does not account for uncertainty, distributional effects, legal constraints, or implementation capacity.",
            "A non-dominated scenario is not automatically recommended; decision-makers must apply context and public-interest criteria.",
        ],
    }
