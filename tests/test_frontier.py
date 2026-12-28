"""Unit tests for cost-versus-score Pareto frontier analysis."""

from __future__ import annotations

import unittest

from upsel.frontier import analyze_pareto_frontier
from upsel.model import model_from_dict


def make_model(scenarios, budget=20, direction="higher_is_better"):
    return model_from_dict({
        "city": "Frontier Test City",
        "budget_million": budget,
        "indicators": [{"name": "access", "weight": 1, "direction": direction}],
        "baseline": {"access": 50},
        "scenarios": scenarios,
    })


class ParetoFrontierTests(unittest.TestCase):
    def test_identifies_non_dominated_cost_score_tradeoffs(self) -> None:
        model = make_model([
            {"name": "cheap_small_gain", "annual_cost_million": 2, "effects": {"access": 2}},
            {"name": "mid_large_gain", "annual_cost_million": 5, "effects": {"access": 8}},
            {"name": "expensive_best_gain", "annual_cost_million": 9, "effects": {"access": 12}},
            {"name": "dominated", "annual_cost_million": 7, "effects": {"access": 4}},
        ])
        result = analyze_pareto_frontier(model)
        self.assertEqual(
            result["overall_frontier"],
            ["cheap_small_gain", "mid_large_gain", "expensive_best_gain"],
        )
        dominated = next(x for x in result["scenarios"] if x["name"] == "dominated")
        self.assertEqual(dominated["dominated_by"], ["mid_large_gain"])

    def test_budget_frontier_excludes_over_budget_scenarios(self) -> None:
        model = make_model([
            {"name": "affordable", "annual_cost_million": 5, "effects": {"access": 4}},
            {"name": "over_budget_best", "annual_cost_million": 25, "effects": {"access": 20}},
        ], budget=10)
        result = analyze_pareto_frontier(model)
        self.assertEqual(result["overall_frontier"], ["affordable", "over_budget_best"])
        self.assertEqual(result["budget_feasible_frontier"], ["affordable"])

    def test_lower_cost_scenario_dominates_equal_score(self) -> None:
        model = make_model([
            {"name": "lower_cost", "annual_cost_million": 2, "effects": {"access": 5}},
            {"name": "higher_cost", "annual_cost_million": 3, "effects": {"access": 5}},
        ])
        result = analyze_pareto_frontier(model)
        self.assertEqual(result["overall_frontier"], ["lower_cost"])
        dominated = next(x for x in result["scenarios"] if x["name"] == "higher_cost")
        self.assertEqual(dominated["dominated_by"], ["lower_cost"])

    def test_higher_score_at_equal_cost_dominates(self) -> None:
        model = make_model([
            {"name": "higher_score", "annual_cost_million": 3, "effects": {"access": 7}},
            {"name": "lower_score", "annual_cost_million": 3, "effects": {"access": 4}},
        ])
        result = analyze_pareto_frontier(model)
        self.assertEqual(result["overall_frontier"], ["higher_score"])

    def test_identical_objectives_remain_tied_on_frontier(self) -> None:
        model = make_model([
            {"name": "option_a", "annual_cost_million": 3, "effects": {"access": 5}},
            {"name": "option_b", "annual_cost_million": 3, "effects": {"access": 5}},
        ])
        result = analyze_pareto_frontier(model)
        self.assertEqual(result["overall_frontier"], ["option_a", "option_b"])

    def test_lower_is_better_effects_use_normalized_score_change(self) -> None:
        model = make_model([
            {"name": "reduced_congestion", "annual_cost_million": 2, "effects": {"access": -8}},
        ], direction="lower_is_better")
        result = analyze_pareto_frontier(model)
        scenario = result["scenarios"][0]
        self.assertEqual(scenario["score_change"], 8.0)
        self.assertTrue(scenario["overall_frontier"])

    def test_budget_frontier_is_empty_when_no_scenario_is_affordable(self) -> None:
        model = make_model([
            {"name": "too_costly", "annual_cost_million": 2, "effects": {"access": 5}},
        ], budget=1)
        result = analyze_pareto_frontier(model)
        self.assertEqual(result["budget_feasible_frontier"], [])
        self.assertTrue(result["scenarios"][0]["overall_frontier"])
        self.assertFalse(result["scenarios"][0]["budget_feasible_frontier"])


if __name__ == "__main__":
    unittest.main()
