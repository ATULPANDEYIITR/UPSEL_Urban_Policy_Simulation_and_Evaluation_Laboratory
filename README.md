# UPSEL | Urban Policy Simulation and Evaluation Laboratory

UPSEL is a small, transparent command-line laboratory for comparing proposed urban policy scenarios against a user-defined baseline. It combines weighted indicators, additive scenario effects, annual cost estimates, and a budget-constrained ranking in a repeatable local workflow.

**Important:** UPSEL is a deterministic screening and comparison tool. It is not a city forecast, causal impact model, engineering model, or substitute for public consultation and distributional analysis. All indicator values, weights, scenario effects, and costs are assumptions supplied by the analyst.

## What it does

- Validates a JSON model before running an evaluation.
- Supports higher-is-better and lower-is-better indicators on a common 0–100 scale.
- Applies each scenario's stated point changes to the baseline and bounds resulting values to 0–100.
- Calculates a weighted composite score for the baseline and each scenario.
- Checks each scenario's annual cost against the configured budget.
- Ranks in-budget scenarios ahead of over-budget scenarios, then by score improvement, lower cost, and name.
- Recommends the highest-scoring positive improvement that stays within budget. It returns no recommendation when no such scenario exists.
- Exports results as JSON or CSV.
- Performs seeded indicator-weight sensitivity analysis and reports recommendation frequency, rank stability, and sampled weight summaries.
- Writes optional SHA-256 run-provenance manifests for evaluation and analytical reports.
- Identifies non-dominated scenarios across annual cost and composite-score improvement, with a separate budget-feasible frontier.
- Includes an optional C++17 weighted-score utility for independent arithmetic checks.

The sample file \`examples/sample_city.json\` is synthetic and exists only to demonstrate the input format. It is not a measured assessment of any real city.

## Requirements

- Python 3.10 or later.
- No third-party Python runtime dependencies.
- CMake 3.20 or later and a C++17 compiler only when building the optional native utility.

## Installation

From the repository root:

\`\`\`bash
python -m pip install .
\`\`\`

The installation exposes the \`upsel\` command. To run without installing the package, use \`python -m upsel\` or \`python main.py\`.

## Quick start

Validate the sample model:

\`\`\`bash
upsel validate examples/sample_city.json
\`\`\`

Evaluate all scenarios and print JSON:

\`\`\`bash
upsel evaluate examples/sample_city.json
\`\`\`

Write JSON results to a file:

\`\`\`bash
upsel evaluate examples/sample_city.json --output results.json --manifest results.run.json
\`\`\`

Export a scenario comparison as CSV:

\`\`\`bash
upsel evaluate examples/sample_city.json --format csv --output results.csv
\`\`\`

The same commands work without installation by replacing \`upsel\` with \`python -m upsel\`.

Run a reproducible indicator-weight sensitivity analysis:

    upsel sensitivity examples/sample_city.json --iterations 1000 --seed 42 --concentration 100

Save the sensitivity report:

    upsel sensitivity examples/sample_city.json --iterations 5000 --seed 42 --output sensitivity.json --manifest sensitivity.run.json

Compare cost/score trade-offs:

    upsel frontier examples/sample_city.json --output frontier.json --manifest frontier.run.json


## Input model

The input is a UTF-8 JSON object with five required top-level fields:

| Field | Meaning |
|---|---|
| \`city\` | Descriptive name for the study area. |
| \`budget_million\` | Maximum annual scenario cost, expressed in the same currency and millions as the scenario costs. |
| \`indicators\` | Non-empty array of uniquely named indicators, each with a positive \`weight\` and a \`direction\`. |
| \`baseline\` | Baseline value for every indicator, each between 0 and 100. |
| \`scenarios\` | Non-empty array of policy options with an annual cost and at least one indicator effect. |

Each indicator's \`direction\` must be \`higher_is_better\` or \`lower_is_better\`. Weights must sum to 1.0, within a small numeric tolerance. Each scenario's \`effects\` object maps indicator names to additive point changes between -100 and 100. Negative changes can be beneficial for lower-is-better indicators, such as congestion or pollution. Final indicator values are bounded to 0–100. Unknown fields, duplicate names, missing baseline indicators, and unknown effect names are rejected rather than silently ignored.

A machine-readable JSON Schema is available at \`schemas/policy-model.schema.json\`. The runtime validator also checks rules that are difficult to express in JSON Schema, including the indicator-weight total and exact matching of baseline/effect keys to indicator names.

Example indicator:

\`\`\`json
{
  "name": "mobility_access",
  "weight": 0.25,
  "direction": "higher_is_better"
}
\`\`\`

Example scenario:

\`\`\`json
{
  "name": "bus_network_redesign",
  "annual_cost_million": 18.5,
  "effects": {
    "mobility_access": 6,
    "air_quality": 3,
    "traffic_congestion": -4
  }
}
\`\`\`

See \`examples/sample_city.json\` for a complete, runnable model.

## Evaluation method

For each indicator, UPSEL converts the outcome to a higher-is-better scale. A lower-is-better indicator is transformed as \`100 - value\`; a higher-is-better indicator is unchanged. It then calculates:

\`composite score = sum(normalized indicator value × indicator weight)\`

The scenario score change is the scenario composite score minus the baseline composite score. Scenario effects are applied once, independently, to the baseline. Ranking uses unrounded score differences; displayed composite scores and score changes are rounded to six decimal places. The recommendation is the in-budget scenario with the largest positive score change. Ties are resolved by lower annual cost and then scenario name. A zero-cost scenario has no cost-efficiency ratio rather than causing division by zero.

The score is a weighted index, not a probability or monetary benefit. It can conceal neighbourhood-level or population-group differences. Analysts should test alternative weights, document evidence for every assumption, assess who benefits and who bears costs, and conduct legal, environmental, fiscal, and public-participation reviews before using results in policy decisions.

## Indicator-weight sensitivity

The sensitivity command perturbs the logarithms of the analyst-supplied indicator weights with independent normal noise, then renormalizes each sampled weight vector to sum to one. The standard deviation of the log-weight perturbation is 1 / sqrt(concentration). Larger concentration values therefore produce smaller departures from the configured weights.

The command holds baseline values, scenario effects, costs, and the budget fixed. It reports the recommendation selected in each iteration, the share of iterations in which the baseline recommendation remains selected, average scenario rank, sampled score-change ranges, and per-indicator weight summaries. Use the same seed and parameters to reproduce a run in the same Python runtime.

The iteration count is restricted to 1–100000. Defaults are 1000 iterations, seed 42, and concentration 100. This is a structured stress test of weight assumptions, not a probability of policy success, a public-preference survey, or an uncertainty model for scenario effects and costs.

## Pareto frontier analysis

Run `upsel frontier MODEL.json` to identify non-dominated scenarios across two objectives: minimize annual cost and maximize composite-score improvement. The report includes the overall frontier and a separate frontier restricted to scenarios within the configured budget. Each scenario lists the options that dominate it. Exact ties remain on the frontier because neither option is strictly better.

The frontier is a decision-support view, not an automatic policy recommendation. It compares the supplied scenarios individually; it does not model combined portfolios or infer implementation effects. An over-budget scenario may appear on the overall frontier while being excluded from the budget-feasible frontier.

## Run provenance manifests

Add `--manifest PATH` to either `evaluate` or `sensitivity` to write a companion JSON provenance record. The record includes the UPSEL version, command and parameters, UTC execution time, Python runtime details, the input model's SHA-256 digest, and the exact rendered result's SHA-256 digest. It records file basenames rather than absolute filesystem paths and does not embed the model or result contents.

Example:

    upsel evaluate examples/sample_city.json --output results.json --manifest results.run.json

The result and manifest each use atomic file replacement. The manifest destination must differ from both the input model and the result destination. The hash supports integrity identification; the manifest is not digitally signed and does not identify or authenticate the analyst. Protect the model, result, and manifest according to the sensitivity of the underlying data.

## Output

JSON output includes the baseline composite score, budget, recommendation, scenario ranking, indicator-level baseline/effect/outcome values, and model limitations. CSV output contains one row per ranked scenario with cost, budget feasibility, composite score, score change, cost-normalized change where defined, and recommendation status.

Exit codes:

- \`0\`: validation or evaluation completed.
- \`2\`: invalid input or an input/output error. The CLI prints a concise error to standard error and does not emit a traceback for expected user errors.

CSV text values that begin with spreadsheet formula characters are prefixed with an apostrophe to reduce formula-injection risk. File exports are written to a temporary file and atomically replaced, so a failed write does not leave a partially written result file.

## Optional C++17 utility

The native \`upsel-score\` executable independently calculates a weighted arithmetic score from value/weight pairs. It is a small arithmetic verification utility; it does not parse the full JSON model or replace the Python scenario engine.

\`\`\`bash
cmake -S . -B build
cmake --build build --config Release
ctest --test-dir build --output-on-failure
\`\`\`

Example:

\`\`\`bash
./build/upsel-score 40 0.25 60 0.75
\`\`\`

Expected output:

\`\`\`text
composite_score=55.00
\`\`\`

On Windows, run the generated \`upsel-score.exe\` from the configured build directory.

## Configuration

The current version reads all model inputs from a JSON file. It does not require API keys, environment variables, a database, a network connection, or paid services. \`.env.example\` is provided to document that no environment variables are currently needed. Keep private datasets and local \`.env\` files out of version control.

## Architecture

\`\`\`text
upsel/
  model.py     Dataclasses and configuration validation
  engine.py    Deterministic indicator and scenario calculations
  sensitivity.py Weight sensitivity and recommendation-stability analysis
  frontier.py    Cost/score Pareto frontier analysis
  provenance.py  SHA-256 run manifests and runtime metadata
  io.py        UTF-8 JSON loading
  cli.py       validate/evaluate/sensitivity/frontier commands and JSON/CSV export
  provenance.py SHA-256 run manifests and runtime metadata
  __main__.py  python -m upsel entry point
examples/
  sample_city.json
schemas/
  policy-model.schema.json
tests/
  test_model.py
  test_engine.py
  test_cli.py
  test_sensitivity.py
  test_sensitivity_cli.py
  test_provenance.py
  test_provenance_cli.py
  test_frontier.py
  test_frontier_cli.py
main.py        Compatibility entry point
main.cpp       Optional C++17 weighted-score utility
CMakeLists.txt Native build and CTest configuration
\`\`\`

## Development and testing

Run the complete Python test suite (including sensitivity-analysis tests):

\`\`\`bash
python -m unittest discover -s tests -v
\`\`\`

Run the native tests:

\`\`\`bash
cmake -S . -B build
cmake --build build --config Release
ctest --test-dir build --output-on-failure
\`\`\`

The GitHub Actions workflow runs Python validation and tests on Python 3.10–3.13, checks the JSON Schema and sample JSON syntax, and builds/tests the C++17 utility on pushes and pull requests.

## Deployment

UPSEL is currently a local, file-driven CLI tool. It has no web server, hosted API, database, or deployment target. Run it on an analyst workstation or in an approved internal batch environment. A hosted deployment would require a separately scoped service, access-control design, data-governance review, and operational requirements; none are assumed here.

## Troubleshooting

- **\`No module named upsel\`:** run commands from the repository root, use \`python -m upsel\`, or install the package with \`python -m pip install .\`.
- **Invalid weight total:** make the indicator weights sum to exactly 1.0 within normal decimal precision.
- **Missing or unknown indicator:** make baseline keys and effect keys match indicator names exactly. Every indicator must have a baseline value.
- **Scenario not recommended:** check its budget feasibility and whether its weighted score change is positive. Over-budget scenarios remain in the results but cannot be selected.
- **Cannot write output:** choose a writable destination. UPSEL creates missing parent directories but cannot override filesystem permissions.
- **CMake/compiler error:** confirm that CMake 3.20+ and a C++17-compatible compiler are installed; Python evaluation does not require the native utility.

## Project status

See \`PLAN.md\` for the definition of done and \`PROGRESS.md\` for completed work, validation results, known limitations, and remaining tasks. Release notes are maintained in \`CHANGELOG.md\`.
