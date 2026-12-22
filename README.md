# UPSEL | Urban Policy Simulation and Evaluation Laboratory

UPSEL is a local command-line laboratory for comparing proposed urban policy scenarios against an analyst-defined baseline. It combines weighted indicators, additive scenario effects, annual cost estimates, and budget-constrained ranking.

**Model boundary:** UPSEL is a deterministic screening and comparison tool. It is not a city forecast, causal impact model, engineering model, or substitute for public consultation and distributional analysis. Indicator values, weights, scenario effects, and costs are assumptions supplied by the analyst. The included city data is synthetic and is not a measured assessment of a real place.

## Features

- Validates a JSON model before evaluation.
- Supports higher-is-better and lower-is-better indicators on a common 0–100 scale.
- Applies scenario point changes to the common baseline and bounds outcomes to 0–100.
- Computes weighted composite scores and score changes.
- Checks annual scenario cost against a user-defined budget.
- Ranks in-budget options before over-budget options, then by score change, lower cost, and name.
- Recommends the largest positive score improvement that fits the budget, or returns no recommendation.
- Exports results as JSON or CSV.
- Includes an optional C++17 weighted-score checker.

## Requirements

- Python 3.10 or later. No third-party Python runtime dependencies.
- CMake 3.20 or later and a C++17 compiler for the optional native utility.

## Installation

From the repository root:

~~~bash
python -m pip install .
~~~

This installs the upsel command. Without installing, use python -m upsel or python main.py.

## Quick start

Validate the example:

~~~bash
upsel validate examples/sample_city.json
~~~

Evaluate and print JSON:

~~~bash
upsel evaluate examples/sample_city.json
~~~

Write JSON or CSV to a file:

~~~bash
upsel evaluate examples/sample_city.json --output results.json
upsel evaluate examples/sample_city.json --format csv --output results.csv
~~~

The same commands work without installation by replacing the upsel command with python -m upsel.

## Input model

The UTF-8 JSON input has five required top-level fields:

| Field | Meaning |
|---|---|
| city | Descriptive name of the study area. |
| budget_million | Maximum annual cost, in user-defined currency millions. |
| indicators | Non-empty array of unique indicator names, positive weights, and directions. |
| baseline | A 0–100 value for every indicator. |
| scenarios | Non-empty array of options with an annual cost and at least one indicator effect. |

Indicator direction must be higher_is_better or lower_is_better. Indicator weights must sum to 1.0 within a small numeric tolerance. Scenario effects map indicator names to additive point changes. A decrease can be beneficial for a lower-is-better indicator such as congestion. Final values are bounded to 0–100.

Example indicator:

~~~json
{
  "name": "mobility_access",
  "weight": 0.25,
  "direction": "higher_is_better"
}
~~~

Example scenario:

~~~json
{
  "name": "bus_network_redesign",
  "annual_cost_million": 18.5,
  "effects": {
    "mobility_access": 6,
    "air_quality": 3,
    "traffic_congestion": -4
  }
}
~~~

See examples/sample_city.json for the complete synthetic model.

## Evaluation method

A lower-is-better indicator is converted to a higher-is-better scale as 100 minus its value. A higher-is-better indicator is unchanged. The composite score is:

composite score = sum(normalized indicator value × indicator weight)

A scenario score change is its composite score minus the baseline composite score. Effects are additive, independent, and applied once to the baseline. The recommendation is the in-budget scenario with the largest positive score change. Ties are resolved by lower annual cost and then scenario name. A zero-cost scenario has no cost-efficiency ratio.

The score is a weighted index, not a probability or monetary benefit. It can hide neighbourhood-level or group-level differences. Analysts should test alternative weights, document the evidence behind assumptions, examine who benefits and who bears the costs, and complete legal, environmental, fiscal, and public-participation reviews before using results in policy decisions.

## Output and exit codes

JSON includes the budget, baseline composite score, recommendation, ranked scenarios, indicator-level baseline/effect/outcome details, and model limitations. CSV contains one row per ranked scenario with cost, budget feasibility, score, score change, cost-normalized change where defined, and recommendation status.

- Exit code 0: validation or evaluation completed.
- Exit code 2: invalid input or input/output error. Expected user errors are printed without a traceback.

## Optional C++17 utility

The upsel-score executable independently calculates a weighted arithmetic score from value/weight pairs. It is an arithmetic verification utility; it does not parse the complete JSON model and does not replace the Python scenario engine.

~~~bash
cmake -S . -B build
cmake --build build --config Release
ctest --test-dir build --output-on-failure
~~~

Example:

~~~bash
./build/upsel-score 40 0.25 60 0.75
~~~

Expected output: composite_score=55.00. On Windows, run upsel-score.exe from the configured build directory.

## Configuration

Model inputs are stored in JSON. No API key, environment variable, database, network connection, or paid service is required. The .env.example file documents that no environment variables are currently needed. Keep private datasets and local .env files out of version control.

## Architecture

~~~text
upsel/
  model.py       Configuration dataclasses and validation
  engine.py      Indicator and scenario calculations
  io.py          UTF-8 JSON loading
  cli.py         Validation/evaluation commands and JSON/CSV export
  __main__.py    python -m upsel entry point
examples/
  sample_city.json
tests/
  test_model.py
  test_engine.py
  test_cli.py
main.py          Compatibility entry point
main.cpp         Optional C++17 weighted-score utility
CMakeLists.txt   Native build and CTest configuration
~~~

## Development and testing

Python tests:

~~~bash
python -m unittest discover -s tests -v
~~~

C++ build and tests:

~~~bash
cmake -S . -B build
cmake --build build --config Release
ctest --test-dir build --output-on-failure
~~~

GitHub Actions runs Python validation and tests on Python 3.10–3.13 and builds/tests the C++17 utility on pushes and pull requests to the main branch.

## Deployment

UPSEL is currently a local, file-driven CLI. It has no web server, hosted API, database, or deployment target. Run it on an analyst workstation or approved internal batch environment. Hosting would require a separately scoped service, access-control design, data-governance review, and operating requirements; none are assumed in this project.

## Troubleshooting

- No module named upsel: run from the repository root, use python -m upsel, or install with python -m pip install .
- Invalid weight total: adjust weights to sum to 1.0.
- Missing or unknown indicator: make baseline keys and effect keys match the indicator names exactly. Every indicator needs a baseline value.
- No recommendation: check whether any scenario fits the budget and has a positive weighted score change.
- Output write error: choose a writable path. Parent directories are created, but filesystem permissions are not overridden.
- CMake/compiler error: confirm CMake 3.20+ and a C++17-compatible compiler are installed. Python evaluation does not require the native utility.

## Project status

See PLAN.md for the definition of done, PROGRESS.md for completed work and remaining verification, and CHANGELOG.md for release notes.
