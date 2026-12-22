"""Deterministic, transparent evaluation of urban policy scenarios."""

from __future__ import annotations

import math
from typing import Any

from .model import Indicator, PolicyModel


def _normalized_value(value: float, indicator: Indicator) -> float:
    """Convert an indicator value to a common higher-is-better scale."""
    if indicator.direction == "lower_is_better":
        return 100.0 - value
    return value


def _composite_score(values: dict[str, float], indicators: tuple[Indicator, ...]) -> float:
    return math.fsum(
        _normalized_value(values[indicator.name], indicator) * indicator.weight
        for indicator in indicators
    )


def evaluate_model(model: PolicyModel) -> dict[str, Any]:
    """Evaluate all scenarios against one baseline and a fixed annual budget.

    Effects are additive indicator-point changes. Outcomes are bounded to [0, 100].
    Recommendation ranking maximizes composite-score improvement among scenarios
    within budget; ties are resolved by lower annual cost and then scenario name.
    """
    baseline_score = _composite_score(dict(model.baseline), model.indicators)
    results: list[dict[str, Any]] = []

    for scenario in model.scenarios:
        outcomes: dict[str, float] = {}
        indicator_results: dict[str, dict[str, float]] = {}
        for indicator in model.indicators:
            baseline_value = model.baseline[indicator.name]
            effect = scenario.effects.get(indicator.name, 0.0)
            outcome = min(100.0, max(0.0, baseline_value + effect))
            outcomes[indicator.name] = outcome
            indicator_results[indicator.name] = {
                "baseline": round(baseline_value, 4),
                "effect": round(effect, 4),
                "outcome": round(outcome, 4),
                "normalized_outcome": round(_normalized_value(outcome, indicator), 4),
            }

        composite_score = _composite_score(outcomes, model.indicators)
        score_change = composite_score - baseline_score
        within_budget = scenario.annual_cost_million <= model.budget_million
        results.append({
            "name": scenario.name,
            "annual_cost_million": round(scenario.annual_cost_million, 4),
            "within_budget": within_budget,
            "indicator_results": indicator_results,
            "composite_score": round(composite_score, 6),
            "score_change": round(score_change, 6),
            "_raw_score_change": score_change,
            "score_change_per_million": (
                round(score_change / scenario.annual_cost_million, 8)
                if scenario.annual_cost_million > 0 else None
            ),
        })

    results.sort(key=lambda item: (
        not item["within_budget"],
        -item["_raw_score_change"],
        item["annual_cost_million"],
        item["name"].casefold(),
    ))
    recommended = next(
        (item["name"] for item in results
         if item["within_budget"] and item["_raw_score_change"] > 0),
        None,
    )
    for item in results:
        item.pop("_raw_score_change", None)

    return {
        "schema_version": "1.0",
        "city": model.city,
        "budget_million": round(model.budget_million, 4),
        "baseline_composite_score": round(baseline_score, 6),
        "ranking_rule": "Highest positive composite-score improvement within budget; ties go to lower cost, then name.",
        "recommended_scenario": recommended,
        "scenarios": results,
        "model_limitations": [
            "This is a deterministic screening model, not a forecast or causal impact estimate.",
            "Indicator values, weights, effects, and costs are user-supplied assumptions.",
            "Effects are additive, independent, and applied once; interactions and time dynamics are not modelled.",
            "The composite score can hide distributional differences; assess impacts across neighbourhoods and groups before decisions.",
        ],
    }
