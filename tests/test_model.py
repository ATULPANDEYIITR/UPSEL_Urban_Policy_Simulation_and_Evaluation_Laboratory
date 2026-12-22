"""Validation tests for policy model configuration."""

from __future__ import annotations

import copy
import json
from pathlib import Path
import unittest

from upsel.model import ModelValidationError, model_from_dict


EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "sample_city.json"


def sample_payload() -> dict:
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


class ModelValidationTests(unittest.TestCase):
    def test_example_model_is_valid(self) -> None:
        model = model_from_dict(sample_payload())
        self.assertEqual(model.city, "Illustrative City")
        self.assertEqual(len(model.indicators), 5)
        self.assertEqual(len(model.scenarios), 4)

    def test_weights_must_sum_to_one(self) -> None:
        payload = sample_payload()
        payload["indicators"][0]["weight"] = 0.4
        with self.assertRaisesRegex(ModelValidationError, "weights must sum"):
            model_from_dict(payload)

    def test_baseline_must_cover_every_indicator(self) -> None:
        payload = sample_payload()
        del payload["baseline"]["air_quality"]
        with self.assertRaisesRegex(ModelValidationError, "Missing baseline"):
            model_from_dict(payload)

    def test_effects_cannot_reference_unknown_indicators(self) -> None:
        payload = sample_payload()
        payload["scenarios"][0]["effects"]["crime_rate"] = 2
        with self.assertRaisesRegex(ModelValidationError, "unknown indicators"):
            model_from_dict(payload)

    def test_indicator_values_must_be_between_zero_and_one_hundred(self) -> None:
        payload = sample_payload()
        payload["baseline"]["air_quality"] = 101
        with self.assertRaisesRegex(ModelValidationError, "at most 100"):
            model_from_dict(payload)

    def test_negative_cost_is_rejected(self) -> None:
        payload = sample_payload()
        payload["scenarios"][0]["annual_cost_million"] = -1
        with self.assertRaisesRegex(ModelValidationError, "at least 0"):
            model_from_dict(payload)

    def test_non_finite_effect_is_rejected(self) -> None:
        payload = sample_payload()
        payload["scenarios"][0]["effects"]["mobility_access"] = float("nan")
        with self.assertRaisesRegex(ModelValidationError, "finite"):
            model_from_dict(payload)

    def test_effects_must_be_bounded_to_indicator_point_range(self) -> None:
        payload = sample_payload()
        payload["scenarios"][0]["effects"]["mobility_access"] = 101
        with self.assertRaisesRegex(ModelValidationError, "at most 100"):
            model_from_dict(payload)

    def test_duplicate_scenario_names_are_rejected_case_insensitively(self) -> None:
        payload = sample_payload()
        duplicate = copy.deepcopy(payload["scenarios"][0])
        duplicate["name"] = duplicate["name"].upper()
        payload["scenarios"].append(duplicate)
        with self.assertRaisesRegex(ModelValidationError, "Duplicate scenario"):
            model_from_dict(payload)

    def test_boolean_is_not_accepted_as_a_number(self) -> None:
        payload = sample_payload()
        payload["budget_million"] = True
        with self.assertRaisesRegex(ModelValidationError, "must be a number"):
            model_from_dict(payload)

    def test_unknown_top_level_field_is_rejected(self) -> None:
        payload = sample_payload()
        payload["budjet_million"] = 10
        with self.assertRaisesRegex(ModelValidationError, "Unknown field.*budjet_million"):
            model_from_dict(payload)

    def test_unknown_indicator_field_is_rejected(self) -> None:
        payload = sample_payload()
        payload["indicators"][0]["weigth"] = 0.25
        with self.assertRaisesRegex(ModelValidationError, "Unknown field.*weigth"):
            model_from_dict(payload)

    def test_control_characters_in_display_names_are_rejected(self) -> None:
        payload = sample_payload()
        payload["scenarios"][0]["name"] = "invalid\nscenario"
        with self.assertRaisesRegex(ModelValidationError, "control characters"):
            model_from_dict(payload)

    def test_non_string_direction_is_rejected_cleanly(self) -> None:
        payload = sample_payload()
        payload["indicators"][0]["direction"] = ["higher_is_better"]
        with self.assertRaisesRegex(ModelValidationError, "direction must be"):
            model_from_dict(payload)

    def test_integer_outside_float_range_is_rejected_cleanly(self) -> None:
        payload = sample_payload()
        payload["budget_million"] = 10 ** 500
        with self.assertRaisesRegex(ModelValidationError, "numeric range"):
            model_from_dict(payload)


if __name__ == "__main__":
    unittest.main()
