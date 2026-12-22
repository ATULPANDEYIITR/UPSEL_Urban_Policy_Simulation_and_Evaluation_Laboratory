"""Configuration models and strict input validation for UPSEL."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any, Mapping


class ModelValidationError(ValueError):
    """Raised when a policy model configuration is invalid."""


@dataclass(frozen=True, slots=True)
class Indicator:
    name: str
    weight: float
    direction: str


@dataclass(frozen=True, slots=True)
class PolicyScenario:
    name: str
    annual_cost_million: float
    effects: Mapping[str, float]


@dataclass(frozen=True, slots=True)
class PolicyModel:
    city: str
    budget_million: float
    indicators: tuple[Indicator, ...]
    baseline: Mapping[str, float]
    scenarios: tuple[PolicyScenario, ...]


def _mapping(value: Any, field: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ModelValidationError(f"'{field}' must be an object.")
    return value


def _number(value: Any, field: str, *, minimum: float | None = None,
            maximum: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ModelValidationError(f"'{field}' must be a number.")
    try:
        number = float(value)
    except OverflowError as exc:
        raise ModelValidationError(f"'{field}' is outside the supported numeric range.") from exc
    if not math.isfinite(number):
        raise ModelValidationError(f"'{field}' must be finite.")
    if minimum is not None and number < minimum:
        raise ModelValidationError(f"'{field}' must be at least {minimum:g}.")
    if maximum is not None and number > maximum:
        raise ModelValidationError(f"'{field}' must be at most {maximum:g}.")
    return number


def _name(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ModelValidationError(f"'{field}' must be a non-empty string.")
    normalized = value.strip()
    if any(ord(character) < 32 for character in normalized):
        raise ModelValidationError(f"'{field}' must not contain control characters.")
    return normalized


def _reject_unknown_keys(value: Mapping[str, Any], field: str, allowed: set[str]) -> None:
    unknown = sorted(set(value) - allowed)
    if unknown:
        raise ModelValidationError(
            f"Unknown field(s) in '{field}': {', '.join(str(key) for key in unknown)}."
        )


def model_from_dict(data: Any) -> PolicyModel:
    """Build and validate a model from decoded JSON data."""
    root = _mapping(data, "root")
    _reject_unknown_keys(
        root, "root", {"city", "budget_million", "indicators", "baseline", "scenarios"}
    )
    city = _name(root.get("city"), "city")
    budget = _number(root.get("budget_million"), "budget_million", minimum=0)

    raw_indicators = root.get("indicators")
    if not isinstance(raw_indicators, list) or not raw_indicators:
        raise ModelValidationError("'indicators' must be a non-empty array.")

    indicators: list[Indicator] = []
    indicator_names: set[str] = set()
    for index, raw in enumerate(raw_indicators):
        item = _mapping(raw, f"indicators[{index}]")
        _reject_unknown_keys(item, f"indicators[{index}]", {"name", "weight", "direction"})
        name = _name(item.get("name"), f"indicators[{index}].name")
        key = name.casefold()
        if key in indicator_names:
            raise ModelValidationError(f"Duplicate indicator name: '{name}'.")
        indicator_names.add(key)

        weight = _number(item.get("weight"), f"indicators[{index}].weight",
                         minimum=0, maximum=1)
        if weight == 0:
            raise ModelValidationError(f"Indicator '{name}' must have a weight greater than zero.")

        direction = item.get("direction")
        if not isinstance(direction, str) or direction not in {
            "higher_is_better", "lower_is_better"
        }:
            raise ModelValidationError(
                f"Indicator '{name}' direction must be 'higher_is_better' or 'lower_is_better'."
            )
        indicators.append(Indicator(name=name, weight=weight, direction=direction))

    weight_total = math.fsum(indicator.weight for indicator in indicators)
    if not math.isclose(weight_total, 1.0, rel_tol=0.0, abs_tol=1e-9):
        raise ModelValidationError(
            f"Indicator weights must sum to 1.0; received {weight_total:.12g}."
        )

    raw_baseline = _mapping(root.get("baseline"), "baseline")
    expected_names = {indicator.name for indicator in indicators}
    baseline_names = set(raw_baseline)
    missing_baseline = sorted(expected_names - baseline_names)
    unknown_baseline = sorted(baseline_names - expected_names)
    if missing_baseline:
        raise ModelValidationError(f"Missing baseline indicators: {', '.join(missing_baseline)}.")
    if unknown_baseline:
        raise ModelValidationError(f"Unknown baseline indicators: {', '.join(unknown_baseline)}.")
    baseline = {
        indicator.name: _number(
            raw_baseline[indicator.name], f"baseline.{indicator.name}", minimum=0, maximum=100
        )
        for indicator in indicators
    }

    raw_scenarios = root.get("scenarios")
    if not isinstance(raw_scenarios, list) or not raw_scenarios:
        raise ModelValidationError("'scenarios' must be a non-empty array.")

    scenarios: list[PolicyScenario] = []
    scenario_names: set[str] = set()
    for index, raw in enumerate(raw_scenarios):
        item = _mapping(raw, f"scenarios[{index}]")
        _reject_unknown_keys(
            item, f"scenarios[{index}]", {"name", "annual_cost_million", "effects"}
        )
        name = _name(item.get("name"), f"scenarios[{index}].name")
        key = name.casefold()
        if key in scenario_names:
            raise ModelValidationError(f"Duplicate scenario name: '{name}'.")
        scenario_names.add(key)

        cost = _number(
            item.get("annual_cost_million"),
            f"scenarios[{index}].annual_cost_million",
            minimum=0,
        )
        raw_effects = _mapping(item.get("effects"), f"scenarios[{index}].effects")
        if not raw_effects:
            raise ModelValidationError(f"Scenario '{name}' must define at least one indicator effect.")

        unknown_effects = sorted(set(raw_effects) - expected_names)
        if unknown_effects:
            raise ModelValidationError(
                f"Scenario '{name}' contains unknown indicators: {', '.join(unknown_effects)}."
            )
        effects = {
            indicator.name: _number(
                raw_effects[indicator.name],
                f"scenarios[{index}].effects.{indicator.name}",
                minimum=-100,
                maximum=100,
            )
            for indicator in indicators
            if indicator.name in raw_effects
        }
        scenarios.append(
            PolicyScenario(name=name, annual_cost_million=cost, effects=effects)
        )

    return PolicyModel(
        city=city,
        budget_million=budget,
        indicators=tuple(indicators),
        baseline=baseline,
        scenarios=tuple(scenarios),
    )
