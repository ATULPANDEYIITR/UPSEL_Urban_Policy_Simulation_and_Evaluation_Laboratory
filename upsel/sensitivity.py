"""Robustness analysis for uncertainty in indicator weights."""

from __future__ import annotations

from dataclasses import dataclass
import math
import random
from typing import Any

from .engine import evaluate_model
from .model import PolicyModel


MAX_ITERATIONS = 100_000


@dataclass(slots=True)
class _OnlineStats:
    """Numerically stable running summary using Welford's algorithm."""

    count: int = 0
    mean: float = 0.0
    m2: float = 0.0
    minimum: float = math.inf
    maximum: float = -math.inf

    def add(self, value: float) -> None:
        self.count += 1
        delta = value - self.mean
        self.mean += delta / self.count
        self.m2 += delta * (value - self.mean)
        self.minimum = min(self.minimum, value)
        self.maximum = max(self.maximum, value)

    def summary(self) -> dict[str, float]:
        variance = self.m2 / self.count if self.count else 0.0
        return {
            "mean": round(self.mean, 8),
            "standard_deviation": round(math.sqrt(max(0.0, variance)), 8),
            "minimum": round(self.minimum, 8),
            "maximum": round(self.maximum, 8),
        }


def analyze_weight_sensitivity(
    model: PolicyModel,
    *,
    iterations: int = 1_000,
    seed: int = 42,
    concentration: float = 100.0,
) -> dict[str, Any]:
    """Measure how indicator-weight perturbations affect scenario ranking.

    Each iteration draws positive weights from a logistic-normal perturbation
    around the analyst-supplied weights, then renormalizes them to sum to one.
    The concentration controls dispersion: larger values produce smaller
    log-weight perturbations (standard deviation 1 / sqrt(concentration)).
    The model, indicator outcomes, costs, and budget remain fixed.
    """
    if isinstance(iterations, bool) or not isinstance(iterations, int):
        raise ValueError("iterations must be an integer.")
    if not 1 <= iterations <= MAX_ITERATIONS:
        raise ValueError(f"iterations must be between 1 and {MAX_ITERATIONS}.")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer.")
    if isinstance(concentration, bool) or not isinstance(concentration, (int, float)):
        raise ValueError("concentration must be a finite positive number.")
    try:
        concentration = float(concentration)
    except OverflowError as exc:
        raise ValueError("concentration must be a finite positive number.") from exc
    if not math.isfinite(concentration) or concentration <= 0:
        raise ValueError("concentration must be a finite positive number.")
    sigma = 1.0 / math.sqrt(concentration)
    if not math.isfinite(sigma):
        raise ValueError("concentration is too small to produce finite weight dispersion.")

    indicator_names = [indicator.name for indicator in model.indicators]
    original_weights = [indicator.weight for indicator in model.indicators]
    original_total = math.fsum(original_weights)
    base_weights = [weight / original_total for weight in original_weights]
    rng = random.Random(seed)

    baseline_normalized = {
        indicator.name: (
            100.0 - model.baseline[indicator.name]
            if indicator.direction == "lower_is_better"
            else model.baseline[indicator.name]
        )
        for indicator in model.indicators
    }

    scenario_outcomes: dict[str, dict[str, float]] = {}
    scenario_costs: dict[str, float] = {}
    scenario_budget: dict[str, bool] = {}
    for scenario in model.scenarios:
        scenario_outcomes[scenario.name] = {
            indicator.name: (
                100.0 - min(
                    100.0,
                    max(
                        0.0,
                        model.baseline[indicator.name]
                        + scenario.effects.get(indicator.name, 0.0),
                    ),
                )
                if indicator.direction == "lower_is_better"
                else min(
                    100.0,
                    max(
                        0.0,
                        model.baseline[indicator.name]
                        + scenario.effects.get(indicator.name, 0.0),
                    ),
                )
            )
            for indicator in model.indicators
        }
        scenario_costs[scenario.name] = scenario.annual_cost_million
        scenario_budget[scenario.name] = (
            scenario.annual_cost_million <= model.budget_million
        )

    weight_stats = {name: _OnlineStats() for name in indicator_names}
    scenario_stats = {
        scenario.name: {
            "rank": _OnlineStats(),
            "score_change": _OnlineStats(),
            "recommendation_count": 0,
            "first_rank_count": 0,
        }
        for scenario in model.scenarios
    }
    recommendation_counts = {scenario.name: 0 for scenario in model.scenarios}
    no_recommendation_count = 0

    for _ in range(iterations):
        log_weights = [
            math.log(weight) + rng.normalvariate(0.0, sigma)
            for weight in base_weights
        ]
        largest_log_weight = max(log_weights)
        scaled_weights = [
            math.exp(value - largest_log_weight) for value in log_weights
        ]
        scaled_total = math.fsum(scaled_weights)
        sampled_weights = [value / scaled_total for value in scaled_weights]

        weights_by_name = dict(zip(indicator_names, sampled_weights, strict=True))
        for name, value in weights_by_name.items():
            weight_stats[name].add(value)

        ranked: list[tuple[str, bool, float, float]] = []
        for scenario in model.scenarios:
            score_change = math.fsum(
                (
                    scenario_outcomes[scenario.name][indicator.name]
                    - baseline_normalized[indicator.name]
                )
                * weights_by_name[indicator.name]
                for indicator in model.indicators
            )
            ranked.append((
                scenario.name,
                scenario_budget[scenario.name],
                score_change,
                scenario_costs[scenario.name],
            ))

        ranked.sort(key=lambda item: (
            not item[1],
            -item[2],
            item[3],
            item[0].casefold(),
        ))

        for rank, (name, _, score_change, _) in enumerate(ranked, start=1):
            stats = scenario_stats[name]
            stats["rank"].add(float(rank))
            stats["score_change"].add(score_change)
        scenario_stats[ranked[0][0]]["first_rank_count"] += 1

        recommendation = next(
            (
                name for name, within_budget, score_change, _ in ranked
                if within_budget and score_change > 0.0
            ),
            None,
        )
        if recommendation is None:
            no_recommendation_count += 1
        else:
            recommendation_counts[recommendation] += 1
            scenario_stats[recommendation]["recommendation_count"] += 1

    baseline_recommendation = evaluate_model(model)["recommended_scenario"]
    baseline_recommendation_count = (
        no_recommendation_count
        if baseline_recommendation is None
        else recommendation_counts[baseline_recommendation]
    )
    scenario_summaries: list[dict[str, Any]] = []
    for name, stats in scenario_stats.items():
        scenario_summaries.append({
            "scenario": name,
            "recommendation_count": stats["recommendation_count"],
            "recommendation_share": round(
                stats["recommendation_count"] / iterations, 6
            ),
            "first_rank_count": stats["first_rank_count"],
            "first_rank_share": round(stats["first_rank_count"] / iterations, 6),
            "mean_rank": stats["rank"].summary()["mean"],
            "mean_score_change": stats["score_change"].summary()["mean"],
            "minimum_score_change": stats["score_change"].summary()["minimum"],
            "maximum_score_change": stats["score_change"].summary()["maximum"],
        })
    scenario_summaries.sort(key=lambda item: (
        -item["recommendation_count"],
        item["mean_rank"],
        item["scenario"].casefold(),
    ))

    all_recommendation_counts = [
        *recommendation_counts.values(),
        no_recommendation_count,
    ]
    return {
        "analysis": "indicator_weight_sensitivity",
        "schema_version": "1.0",
        "city": model.city,
        "iterations": iterations,
        "seed": seed,
        "concentration": concentration,
        "log_weight_standard_deviation": round(sigma, 8),
        "baseline_recommendation": baseline_recommendation,
        "baseline_recommendation_share": round(
            baseline_recommendation_count / iterations, 6
        ),
        "most_frequent_recommendation_share": round(
            max(all_recommendation_counts, default=0) / iterations, 6
        ),
        "no_recommendation_share": round(no_recommendation_count / iterations, 6),
        "recommendation_frequencies": [
            {
                "scenario": name,
                "count": count,
                "share": round(count / iterations, 6),
            }
            for name, count in sorted(
                recommendation_counts.items(),
                key=lambda item: (-item[1], item[0].casefold()),
            )
        ] + [{
            "scenario": None,
            "count": no_recommendation_count,
            "share": round(no_recommendation_count / iterations, 6),
        }],
        "indicator_weight_summary": [
            {
                "indicator": name,
                "baseline_weight": round(base_weights[index], 8),
                **weight_stats[name].summary(),
            }
            for index, name in enumerate(indicator_names)
        ],
        "scenario_stability": scenario_summaries,
        "methodology": (
            "Each iteration perturbs log indicator weights with independent "
            "normal noise, renormalizes weights to sum to one, and re-ranks "
            "the unchanged scenario outcomes using the existing budget and "
            "tie-breaking rules. Larger concentration means less perturbation."
        ),
        "limitations": [
            "This is a sensitivity analysis of indicator weights, not a forecast, causal estimate, or probability of policy success.",
            "Indicator baselines, scenario effects, costs, and the budget are held fixed; their uncertainty is not modelled.",
            "The logistic-normal perturbation is an analyst-facing stress test, not an empirically estimated distribution of public preferences.",
            "Results depend on the supplied baseline weights, concentration, iteration count, and random seed.",
            "A stable composite ranking does not replace distributional, legal, environmental, fiscal, or public-participation assessment.",
        ],
    }
