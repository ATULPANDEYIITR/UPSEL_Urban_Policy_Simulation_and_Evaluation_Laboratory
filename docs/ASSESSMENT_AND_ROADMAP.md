# UPSEL repository assessment and development roadmap

Assessment date: 28 December 2026  
Repository: ATULPANDEYIITR/UPSEL_Urban_Policy_Simulation_and_Evaluation_Laboratory  
Assessed baseline: main at 3848634e3932c7aa5dd3fb1ea9752e78ff48a45e

## Executive assessment

UPSEL is a small, dependency-light Python command-line application with an optional C++17 arithmetic checker. It is not currently a hosted urban-planning platform. Its current design is appropriate for local, analyst-driven screening of user-supplied policy scenarios; a database, authentication system, web interface, and hosted API are not present and should not be represented as existing capabilities.

The first development milestone on feat/weight-sensitivity-analysis adds seeded indicator-weight sensitivity analysis without changing the existing policy-model input schema or the default evaluation method. It is a robustness analysis of weight assumptions, not a forecast or an estimate of policy outcomes.

## Repository inventory

At the assessed main baseline, the recursive Git tree contained 23 tracked files:

- Python package: upsel/__init__.py, __main__.py, cli.py, engine.py, io.py, and model.py.
- Python tests: tests/test_model.py, tests/test_engine.py, and tests/test_cli.py.
- Model contract and sample: schemas/policy-model.schema.json and examples/sample_city.json.
- Native utility: main.cpp and CMakeLists.txt.
- Packaging and entry points: pyproject.toml and main.py.
- CI: .github/workflows/ci.yml.
- Project documentation/configuration: README.md, PLAN.md, PROGRESS.md, CHANGELOG.md, .editorconfig, .env.example, and .gitignore.

Repository metadata confirmed that main is the default branch, the repository is public, and the connected account has push/admin permission. The inspected branch list contained main and backup-before-agent. No pull requests were found at the time of assessment. The latest main commit was 3848634e3932c7aa5dd3fb1ea9752e78ff48a45e, dated 22 December 2026.

## Existing capabilities

1. Strict JSON model parsing and validation, including duplicate-key rejection.
2. Higher-is-better and lower-is-better indicators normalized to a common 0–100 scale.
3. Positive indicator weights validated to sum to one.
4. Additive scenario effects, with bounded outcomes.
5. Weighted baseline and scenario composite scores.
6. Annual cost and budget feasibility screening.
7. Deterministic ranking and recommendation tie-breaking.
8. JSON and CSV result exports.
9. Atomic output-file replacement.
10. CSV spreadsheet-formula mitigation for scenario names.
11. An optional independent C++17 weighted-score utility.
12. Python unittest coverage and C++ CTest checks.
13. GitHub Actions testing on Python 3.10–3.13 and a C++17 build.
14. A JSON Schema, synthetic sample model, installation guide, architecture description, and limitations statement.

## Architecture and quality findings

| Area | Assessment |
|---|---|
| Architecture | Small, understandable package with a clear model/engine/I/O/CLI separation. |
| Frontend | No frontend; the product is a CLI. |
| Backend/API | No network service or API endpoints. |
| Database | No database, migrations, or persistence layer. |
| Authentication | None; the current tool is a local single-user process. |
| Security | Strict input checks, duplicate JSON-key rejection, atomic writes, and CSV formula mitigation are present. |
| Logging/monitoring | No structured application logging, telemetry, or service monitoring; not essential for the present local CLI. |
| Performance | Evaluation is a straightforward in-memory calculation. No benchmark suite or large-model performance budget is defined. |
| Testing | Existing model, engine, and CLI tests are useful. CI compiles sources, runs tests, validates JSON, and builds the native utility. |
| CI/CD | CI exists, but static analysis, type checking, coverage thresholds, dependency review, and security scanning are not configured. |
| Dependencies | No third-party Python runtime dependencies. The build requirement uses a setuptools version floor; Actions use major-version tags. |
| Deployment | No Docker image, service deployment, or hosted environment. This matches the documented local-CLI scope. |
| Governance/docs | README and project logs explain limitations. No dedicated security policy, assessment/roadmap, output schema, or provenance manifest existed at baseline. |
| Repository hygiene | No license file was present in the inspected tree. The intended license should be selected by the maintainer rather than guessed. |

The prior PROGRESS.md records successful 0.1.1 CI runs on the default branch. In this execution, a local clone was not possible because the runtime could not resolve github.com; development and remote commits therefore use the authenticated GitHub integration. The feature branch's own CI results must be checked independently.

## Priority roadmap

Status refers to the development state on this branch. Items described as future are proposals, not existing features.

### P0: analytical capabilities that fit the current CLI

1. **Indicator-weight sensitivity analysis — implemented.** Seeded logistic-normal weight perturbations, recommendation stability, rank summaries, and sampled weight statistics.
2. **Run provenance manifests — implemented on the development branch.** Optional companion records include model/result SHA-256, application version, runtime, parameters, UTC execution time, and privacy-conscious path metadata.
3. **Pareto frontier analysis — implemented on the development branch.** Identifies non-dominated cost/score scenarios and separately reports the budget-feasible frontier without implying that individual scenarios can be combined.
4. **Cross-model comparison.** Compare results from two separately validated model files and expose changed indicators and assumptions.
5. **Batch evaluation.** Evaluate a directory or explicit list of model files with stable per-file error reporting.
6. **Machine-readable result contract.** Publish a JSON Schema for evaluation and sensitivity outputs and validate representative outputs in CI.
7. **Indicator contribution analysis.** Explain which weighted indicator changes contribute to each composite-score delta.
8. **Budget stress testing.** Re-run affordability screening across a specified budget range without modifying baseline model data.

### P1: deeper policy-analysis modules

9. **Outcome uncertainty bands.** Allow analysts to supply low/base/high effect assumptions and report ranges without presenting them as probability intervals.
10. **Cost uncertainty.** Stress-test annual costs and budget headroom using explicitly supplied ranges.
11. **Distributional impact model.** Represent effects by neighbourhood or population group and flag unequal outcomes.
12. **Multi-period policy effects.** Add time horizons, ramp-up assumptions, and transparent discounting for multi-year costs.
13. **Scenario interaction model.** Require explicit interaction assumptions before modelling overlapping policy interventions.
14. **Portfolio evaluation.** Evaluate policy combinations only after interaction and cost-additivity semantics are specified.
15. **Evidence provenance fields.** Attach source, date, confidence description, and analyst notes to assumptions.
16. **Constraint engine.** Support eligibility, statutory, environmental, and resource constraints as validated rules.
17. **Alternative-weight profiles.** Compare named stakeholder or institutional weight profiles supplied by analysts.
18. **Sensitivity visualizations.** Add charts only when a stable machine-readable analytical output contract exists.

### P2: optional platform architecture

19. **Domain/application separation.** Keep the pure calculation core independent of CLI, storage, and transport adapters.
20. **Optional REST API.** Add versioned endpoints only after request limits, error contracts, and access control are designed.
21. **Web scenario workspace.** Provide model editing, comparison, and result visualization without weakening local/offline usage.
22. **Persistence adapter.** Start with optional SQLite for local projects; consider PostgreSQL only for multi-user workloads.
23. **Authentication and role-based authorization.** Add only if a shared service is introduced; do not add fake local-user roles.
24. **Audit trail.** Record authenticated actor, model version, inputs hash, operation, and timestamp in a hosted deployment.
25. **Background job execution.** Add task queues and cancellation only when analysis workloads justify asynchronous processing.
26. **Operational observability.** Add structured logs, health checks, metrics, and alerting for a real service deployment.
27. **Docker and deployment automation.** Build reproducible images, secure runtime defaults, backups, and environment-specific deployment workflows.
28. **Geospatial interoperability.** Import validated neighbourhood data through a carefully scoped optional adapter with explicit coordinate reference metadata.

### Quality, security, and maintainability work

29. **Static quality gates.** Add formatting, lint, type checking, and coverage reporting with agreed thresholds.
30. **Security automation.** Add dependency review, automated update configuration, and supported static/security scans.
31. **Supply-chain hardening.** Pin critical GitHub Actions to immutable SHAs where practical and generate an SBOM for packaged releases.
32. **Performance benchmarks.** Measure parse, evaluation, sensitivity, and batch throughput on synthetic models of increasing size.
33. **License and contribution governance.** Select and publish an explicit license, contribution guide, and maintainer policies.
34. **Accessibility and usability.** Improve CLI error guidance and, if a web UI is later approved, test keyboard access and semantic markup.

## Development guardrails

- Preserve the existing JSON model contract unless a versioned schema migration is introduced.
- Keep the deterministic baseline evaluator unchanged unless a specific defect is demonstrated.
- Keep the calculation core dependency-light and usable offline.
- Do not claim predictions, causal effects, public preferences, or statistical confidence that the model does not estimate.
- Do not add database, API, authentication, or hosting components merely to increase file count.
- Require tests and documentation for every new analytical field and command.
- Keep each substantive milestone in a separate, reviewable commit on a development branch.
- Merge to main only after explicit maintainer review and successful checks.
