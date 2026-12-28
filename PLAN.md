# UPSEL implementation plan

## Project scope

Deliver a local, dependency-light urban policy scenario screening tool. It will compare analyst-supplied indicator baselines and policy effects, calculate a transparent weighted score, screen scenario costs against a budget, and export reproducible results. The model will not claim causal identification, citywide forecasting, or automatic policy approval.

## Definition of done

- [x] Define and document the input schema and model limitations.
- [x] Implement strict validation for indicators, weights, baselines, costs, and scenario effects.
- [x] Implement deterministic baseline/scenario scoring and budget-constrained ranking.
- [x] Provide a runnable synthetic example and JSON/CSV CLI output.
- [x] Preserve the existing Python entry point and provide an optional C++17 score checker.
- [x] Add unit, integration, CLI, C++ build, and native tests.
- [x] Add GitHub Actions for Python and C++ validation.
- [x] Document installation, usage, configuration, architecture, limitations, and troubleshooting.
- [x] Add changelog, progress log, environment example, and development ignore rules.
- [x] Add JSON Schema, reject unknown fields, harden CSV exports, and write result files atomically.
- [x] Use unrounded score differences for ranking and add regression tests for precision.
- [x] Verify a fresh remote checkout, installation, sample validation, Python tests, C++ build/tests, and JSON/CSV output through GitHub Actions.
- [x] Confirm GitHub Actions succeeds on the latest implementation and schema-check commits.
- [ ] Create the 0.1.1 release tag. The available GitHub connection does not expose tag/release writes, and local git push is blocked by DNS.
- [x] Add seeded indicator-weight sensitivity analysis without changing the existing model input schema or baseline evaluator.
- [x] Add sensitivity CLI output, seeded reproducibility tests, recommendation stability summaries, and feature-branch CI execution.
- [x] Add optional SHA-256 run provenance manifests with runtime metadata and command parameters.
- [x] Add Pareto frontier analysis for cost/score trade-offs and the budget-feasible subset.
- [ ] Add cross-model comparison reports.

## Prioritized milestones

1. **Baseline and preservation:** verify repository access, record the starting commit, and preserve the starting state.
2. **Core engine:** build a validated policy model, transparent scoring engine, sample input, and CLI.
3. **Quality gates:** add automated tests, CMake/CTest checks, and GitHub Actions.
4. **Documentation:** complete README, changelog, progress tracking, and configuration notes.
5. **Remote verification:** push stable commits, inspect CI, and tag a release only when checks pass.

## Design decisions

- Python is the primary scenario engine because JSON model ingestion, validation, and reproducible exports are central to the inferred project purpose.
- The implementation uses only the Python standard library at runtime.
- The existing C++/CMake scaffold is retained as a small independent weighted-score verification utility rather than being presented as a second full simulation engine.
- Indicator values and effects use a 0–100 scale. Weights sum to 1.0. Costs are annual and denominated in user-defined currency millions; the tool does not infer a currency.
- The recommendation rule selects the largest positive composite-score improvement among scenarios that fit the configured budget. It does not optimize cost-effectiveness or estimate social welfare.
