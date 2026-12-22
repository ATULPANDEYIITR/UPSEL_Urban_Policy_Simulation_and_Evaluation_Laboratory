# Changelog

All notable project changes are documented here.

## 0.1.1 - 2026-12-22

### Improved

- Added a machine-readable JSON Schema and strict rejection of unknown fields.
- Bounded scenario indicator effects to the valid point-change interval.
- Protected CSV exports against spreadsheet formula injection in scenario names.
- Made file exports atomic to prevent partial result files after write failures.
- Used full-precision scenario deltas for ranking while exposing six-decimal score values.
- Added regression tests for validation, score precision, CSV safety, and atomic output.

## 0.1.0 - 2026-12-22

### Added

- Validated JSON configuration for weighted urban indicators and policy scenarios.
- Deterministic baseline and scenario evaluation with bounded indicator outcomes.
- Annual budget screening, scenario ranking, and a transparent recommendation rule.
- Python CLI commands for model validation and JSON/CSV evaluation.
- Synthetic example model and automated Python tests.
- Optional C++17 weighted-score verification utility with CMake/CTest coverage.
- GitHub Actions checks for supported Python versions and C++ builds.
- Project, architecture, setup, usage, and limitations documentation.

### Notes

- This release is a screening prototype using analyst-supplied assumptions. It is not a causal or predictive urban model.
