# UPSEL implementation plan

## Scope

Deliver a local, dependency-light urban policy scenario screening tool. Compare analyst-supplied indicator baselines and policy effects, calculate a transparent weighted score, screen scenario costs against a budget, and export reproducible results. The model must not claim causal identification, citywide forecasting, or automatic policy approval.

## Definition of done

- [x] Define and document the input schema and model limitations.
- [x] Implement strict validation for indicators, weights, baselines, costs, and scenario effects.
- [x] Implement deterministic baseline/scenario scoring and budget-constrained ranking.
- [x] Provide a runnable synthetic example and JSON/CSV CLI output.
- [x] Preserve the Python entry point and provide an optional C++17 score checker.
- [x] Add unit, integration, CLI, C++ build, and native tests.
- [x] Add GitHub Actions for Python and C++ validation.
- [x] Document installation, usage, configuration, architecture, limitations, and troubleshooting.
- [x] Add changelog, progress log, environment example, and development ignore rules.
- [x] Confirm GitHub Actions succeeds on the current documented main branch.
- [ ] Verify install, build, test, and README commands from a fresh Git clone.
- [ ] Create a release tag after all remote checks are complete and tag creation is available.

## Prioritized milestones

1. **Baseline and preservation:** verify repository access, record the starting commit, and preserve the original state.
2. **Core engine:** create a validated policy model, transparent scoring engine, sample input, and CLI.
3. **Quality gates:** add automated tests, CMake/CTest checks, and GitHub Actions.
4. **Documentation:** complete README, changelog, progress tracking, and configuration notes.
5. **Remote verification:** publish stable commits, inspect CI, and create a release tag only when checks pass.

## Design decisions

- Python is the primary scenario engine because JSON ingestion, validation, and reproducible exports fit the inferred project purpose.
- The runtime uses only the Python standard library.
- The existing C++/CMake scaffold is retained as a small independent weighted-score verification utility, not a second full simulation engine.
- Indicator values and effects use a 0–100 scale. Weights sum to 1.0. Costs are annual and use a user-defined currency in millions; the tool does not infer a currency.
- The recommendation selects the largest positive composite-score improvement among scenarios within budget. It does not optimize cost-effectiveness or estimate social welfare.
