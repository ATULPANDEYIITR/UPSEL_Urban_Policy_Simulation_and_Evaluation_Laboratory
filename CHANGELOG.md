# Changelog

All notable project changes are documented here.

## 0.2.0 - 2026-12-28 (development branch)

### Added

- Added deterministic, seeded indicator-weight sensitivity analysis using a logistic-normal perturbation model.
- Added recommendation-frequency, baseline-recommendation stability, scenario-rank, score-change, and sampled-weight summaries.
- Added a sensitivity CLI command with iteration, seed, and concentration controls.
- Added unit and CLI integration tests for reproducibility, normalized weights, recommendation accounting, validation, and safe exports.
- Expanded CI to run on feature branches and smoke-test the sensitivity report.
- Added optional SHA-256 run-provenance manifests for evaluation and analytical outputs.
- Added a Pareto frontier report for annual cost and composite-score improvement, including a budget-feasible frontier and explicit dominator lists.
- Added manifest unit and CLI tests covering hashes, privacy-conscious path handling, and output collisions.

### Notes

- This is a development milestone on feat/weight-sensitivity-analysis. It has not been merged into main or published as a release.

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
