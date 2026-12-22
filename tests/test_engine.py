"""Scenario evaluation tests."""

from __future__ import annotations

import json
from pathlib import Path
import unittest

from upsel.engine import evaluate_model
from upsel.model import model_from_dict


EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "sample_city.json"


class EngineTests(unittest.TestCase):
    def setUp(self) -> None:
        payload = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        self.model = model_from_dict(payload)

    def test_in_budget_scenarios_rank_ahead_of_over_budget_scenarios(self) -> None:
        result = evaluate_model(self.model)
        self.assertTrue(all(item["within_budget"] for item in result["scenarios"][:3]))
        self.assertEqual(result["scenarios"][-1]["name"], "citywide_road_widening")

    def test_recommendation_is_positive_and_within_budget(self) -> None:
        result = evaluate_model(self.model)
        selected = next(
            item for item in result["scenarios"]
            if item["name"] == result["recommended_scenario"]
        )
        self.assertTrue(selected["within_budget"])
        self.assertGreater(selected["score_change"], 0)

    def test_lower_is_better_indicator_improves_when_raw_value_falls(self) -> None:
        payload = {
            "city": "Test City",
            "budget_million": 10,
            "indicators": [
                {"name": "congestion", "weight": 1, "direction": "lower_is_better"}
            ],
            "baseline": {"congestion": 60},
            "scenarios": [
                {"name": "reduced_congestion", "annual_cost_million": 2,
                 "effects": {"congestion": -10}}
            ],
        }
        result = evaluate_model(model_from_dict(payload))
        scenario = result["scenarios"][0]
        self.assertEqual(scenario["composite_score"], 50.0)
        self.assertEqual(scenario["score_change"], 10.0)

    def test_outcomes_are_clamped_to_zero_and_one_hundred(self) -> None:
        payload = {
            "city": "Test City",
            "budget_million": 5,
            "indicators": [
                {"name": "service_access", "weight": 1, "direction": "higher_is_better"}
            ],
            "baseline": {"service_access": 95},
            "scenarios": [
                {"name": "large_gain", "annual_cost_million": 1,
                 "effects": {"service_access": 20}}
            ],
        }
        result = evaluate_model(model_from_dict(payload))
        self.assertEqual(result["scenarios"][0]["indicator_results"]["service_access"]["outcome"], 100)

    def test_no_recommendation_when_all_scenarios_exceed_budget(self) -> None:
        payload = {
            "city": "Test City",
            "budget_million": 0,
            "indicators": [
                {"name": "access", "weight": 1, "direction": "higher_is_better"}
            ],
            "baseline": {"access": 40},
            "scenarios": [
                {"name": "improve_access", "annual_cost_million": 1,
                 "effects": {"access": 5}}
            ],
        }
        result = evaluate_model(model_from_dict(payload))
        self.assertIsNone(result["recommended_scenario"])

    def test_ranking_uses_unrounded_scores_for_small_improvements(self) -> None:
        payload = {
            "city": "Precision City",
            "budget_million": 10,
            "indicators": [
                {"name": "access", "weight": 1, "direction": "higher_is_better"}
            ],
            "baseline": {"access": 50},
            "scenarios": [
                {"name": "slightly_better", "annual_cost_million": 2,
                 "effects": {"access": 0.00004}},
                {"name": "cheaper_but_worse", "annual_cost_million": 1,
                 "effects": {"access": 0.00003}},
            ],
        }
        result = evaluate_model(model_from_dict(payload))
        self.assertEqual(result["scenarios"][0]["name"], "slightly_better")
        self.assertEqual(result["recommended_scenario"], "slightly_better")
        self.assertEqual(result["scenarios"][0]["score_change"], 0.00004)
        self.assertNotIn("_raw_score_change", result["scenarios"][0])

    def test_equal_score_tie_breaks_by_cost_then_name(self) -> None:
        payload = {
            "city": "Tie City",
            "budget_million": 10,
            "indicators": [
                {"name": "access", "weight": 1, "direction": "higher_is_better"}
            ],
            "baseline": {"access": 50},
            "scenarios": [
                {"name": "zeta", "annual_cost_million": 2,
                 "effects": {"access": 5}},
                {"name": "beta", "annual_cost_million": 1,
                 "effects": {"access": 5}},
                {"name": "alpha", "annual_cost_million": 1,
                 "effects": {"access": 5}},
            ],
        }
        result = evaluate_model(model_from_dict(payload))
        self.assertEqual([item["name"] for item in result["scenarios"]], ["alpha", "beta", "zeta"])
        self.assertEqual(result["recommended_scenario"], "alpha")

    def test_free_scenario_has_no_division_by_zero(self) -> None:
        payload = {
            "city": "Test City",
            "budget_million": 0,
            "indicators": [
                {"name": "access", "weight": 1, "direction": "higher_is_better"}
            ],
            "baseline": {"access": 40},
            "scenarios": [
                {"name": "free_change", "annual_cost_million": 0,
                 "effects": {"access": 1}}
            ],
        }
        result = evaluate_model(model_from_dict(payload))
        self.assertIsNone(result["scenarios"][0]["score_change_per_million"])
        self.assertEqual(result["recommended_scenario"], "free_change")


if __name__ == "__main__":
    unittest.main()
