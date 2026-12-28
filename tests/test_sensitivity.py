"""Tests for deterministic indicator-weight sensitivity analysis."""

from __future__ import annotations

import json
from pathlib import Path
import unittest

from upsel.model import model_from_dict
from upsel.sensitivity import analyze_weight_sensitivity


EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "sample_city.json"


def sample_model():
    return model_from_dict(json.loads(EXAMPLE.read_text(encoding="utf-8")))


class WeightSensitivityTests(unittest.TestCase):
    def test_same_seed_produces_identical_results(self) -> None:
        model = sample_model()
        first = analyze_weight_sensitivity(model, iterations=150, seed=19)
        second = analyze_weight_sensitivity(model, iterations=150, seed=19)
        self.assertEqual(first, second)

    def test_recommendation_counts_cover_every_iteration(self) -> None:
        result = analyze_weight_sensitivity(sample_model(), iterations=120, seed=7)
        total = sum(item["count"] for item in result["recommendation_frequencies"])
        self.assertEqual(total, 120)
        self.assertGreaterEqual(result["baseline_recommendation_share"], 0.0)
        self.assertLessEqual(result["baseline_recommendation_share"], 1.0)
        self.assertGreaterEqual(result["most_frequent_recommendation_share"], 0.0)
        self.assertLessEqual(result["most_frequent_recommendation_share"], 1.0)
        self.assertGreaterEqual(result["no_recommendation_share"], 0.0)
        self.assertLessEqual(result["no_recommendation_share"], 1.0)

    def test_weight_summaries_are_normalized_and_bounded(self) -> None:
        result = analyze_weight_sensitivity(sample_model(), iterations=100, seed=3)
        summaries = result["indicator_weight_summary"]
        self.assertAlmostEqual(sum(item["mean"] for item in summaries), 1.0, places=7)
        for item in summaries:
            self.assertLessEqual(item["minimum"], item["mean"])
            self.assertLessEqual(item["mean"], item["maximum"])
            self.assertGreaterEqual(item["minimum"], 0.0)
            self.assertLessEqual(item["maximum"], 1.0)

    def test_single_indicator_has_no_weight_variation(self) -> None:
        payload = {
            "city": "Single Indicator City",
            "budget_million": 5,
            "indicators": [
                {"name": "access", "weight": 1, "direction": "higher_is_better"}
            ],
            "baseline": {"access": 40},
            "scenarios": [
                {"name": "improve", "annual_cost_million": 1, "effects": {"access": 5}}
            ],
        }
        result = analyze_weight_sensitivity(
            model_from_dict(payload), iterations=40, seed=1, concentration=0.5
        )
        weight = result["indicator_weight_summary"][0]
        self.assertEqual(weight["minimum"], 1.0)
        self.assertEqual(weight["maximum"], 1.0)
        self.assertEqual(result["recommendation_frequencies"][0]["scenario"], "improve")
        self.assertEqual(result["recommendation_frequencies"][0]["count"], 40)

    def test_invalid_iteration_count_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "iterations must be between"):
            analyze_weight_sensitivity(sample_model(), iterations=0)

    def test_iteration_cap_prevents_accidental_unbounded_work(self) -> None:
        with self.assertRaisesRegex(ValueError, "iterations must be between"):
            analyze_weight_sensitivity(sample_model(), iterations=100_001)

    def test_non_finite_concentration_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "finite positive"):
            analyze_weight_sensitivity(sample_model(), concentration=float("nan"))

    def test_zero_concentration_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "finite positive"):
            analyze_weight_sensitivity(sample_model(), concentration=0)

    def test_seed_must_be_an_integer(self) -> None:
        with self.assertRaisesRegex(ValueError, "seed must be an integer"):
            analyze_weight_sensitivity(sample_model(), seed=True)


if __name__ == "__main__":
    unittest.main()
