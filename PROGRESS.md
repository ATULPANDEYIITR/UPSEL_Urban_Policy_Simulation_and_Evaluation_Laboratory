# UPSEL progress log

## Current status

The UPSEL 0.1.1 hardening changes, tests, CI workflow, and documentation are published on the default branch. Local validation passed. GitHub Actions passed on the final documentation commit, including a clean checkout, package installation, sample validation, Python test matrix, C++ build/tests, and JSON/CSV export checks. The only planned release operation still blocked is creation of the 0.1.1 Git tag.

## Repository baseline

- Default branch: \`main\`
- Starting commit: \`003b5306c587c0dedb29ccc0e69a5d25d61cf312\`
- Starting tree: \`.gitignore\`, \`CMakeLists.txt\`, \`README.md\`, \`main.cpp\`, \`main.py\`
- Starting README: project title only.
- Starting Python and C++ programs: initialization messages only.
- Starting tests and CI workflows: none.
- Starting local baseline: Python script and CMake/C++ build both passed; no tests existed.

## Completed work

- [x] Verified GitHub repository read and push permissions.
- [x] Created \`backup-before-agent\` branch at the starting commit.
- [x] Added a validated Python policy-model schema and deterministic scenario engine.
- [x] Added budget feasibility, weighted score comparison, bounded outcomes, and documented recommendation rules.
- [x] Added \`validate\` and \`evaluate\` CLI commands with JSON and CSV output.
- [x] Added a clearly labelled synthetic city example.
- [x] Retained the C++17/CMake path as a weighted-score verification utility with CTest coverage.
- [x] Added Python unit, integration, validation, and CLI tests.
- [x] Added project packaging, CI workflow, \`.env.example\`, \`.gitignore\`, README, PLAN, and CHANGELOG.
- [x] Added strict unknown-field rejection, control-character rejection, and bounded scenario effects.
- [x] Hardened CSV output against spreadsheet-formula injection in scenario names.
- [x] Added atomic result-file replacement, preserving prior output if replacement fails.
- [x] Changed ranking to use full-precision score deltas while rounding displayed output to six decimals.
- [x] Added a machine-readable JSON Schema and schema syntax checks to CI.
- [x] Bumped package version to 0.1.1.
- [x] Expanded the regression suite to 32 Python tests; all pass locally.
- [x] C++ build and both CTest checks pass locally.
- [x] Package wheel builds and installs; version command reports 0.1.1.
- [x] Sample model validation and JSON/CSV export smoke tests pass locally.
- [x] GitHub Actions run \`51087050107\` passed all five jobs on \`02057ddd8700c452b5cccae922d4986da3006e72\`.
- [x] GitHub Actions run \`51087146178\` passed all five jobs on \`b8efc2fec43a474a5bc59db4bafb7f890f77de6f\`.
- [x] GitHub Actions run \`51087508427\` passed all five jobs on final documentation commit \`67fe60ca50e0a568ee82677247a1e9e70617b92b\`.

## Published implementation commits

- \`ce1628d4eec2f5977ebb420ee0b75d30ce32fbba\` — \`feat: implement urban policy scenario evaluation\`
- \`4d05f71b1bb6f419f0baf5c8de222165af80a221\` — \`build: add C++ score check and continuous integration\`
- \`0f392517af95a28e31210e731380de4f43d731b2\` — \`docs: document UPSEL usage and project status\`
- \`b4615dfb535fbb8b98d03557d25c36b26939a388\` — \`docs: record verified CI and completion status\`
- \`02057ddd8700c452b5cccae922d4986da3006e72\` — \`fix: harden policy validation and result exports\`
- \`b8efc2fec43a474a5bc59db4bafb7f890f77de6f\` — \`build: validate policy schema in continuous integration\`
- \`67fe60ca50e0a568ee82677247a1e9e70617b92b\` — \`docs: finalize UPSEL 0.1.1 release notes and status\`

## Decisions and constraints

- The connected GitHub account has admin and push permission. The repository remains public and the default branch is \`main\`.
- The backup branch still points to the original commit. It is a branch backup, not a Git tag.
- The available GitHub tools expose branch/commit and read operations, but no tag or release write action. A \`v0.1.1\` tag has not been created and must not be described as created.
- A local \`git clone\` attempt failed because this execution environment could not resolve \`github.com\`. GitHub Actions successfully checked out the pushed commits and completed installation, build, tests, and output checks, providing remote fresh-checkout verification.
- The connected GitHub integration returned 403 for branch-protection settings, so those settings could not be independently inspected. All branch updates were non-forced fast-forward updates; no protection bypass was used.
- UPSEL is a local CLI, not a web application. No hosting/deployment target or credentials exist in the repository, so no deployment/live URL is configured.
- No external runtime dependencies or paid services are required.

## Remaining item

- [ ] Create the 0.1.1 Git tag/release when a GitHub or Git access method with tag-write capability is available.


## Development branch: weight sensitivity milestone (2026-12-28)

- Branch: feat/weight-sensitivity-analysis
- Main baseline: 3848634e3932c7aa5dd3fb1ea9752e78ff48a45e
- Feature commit: ea4725bb160d6081a5dda6dbfbd63c4e5598d4ba
- Test correction commit: 9c738ff0a6ff908ca55911f46bda058872600a21
- Added a stdlib-only logistic-normal indicator-weight perturbation engine with a seeded random generator and a 100000-iteration safety cap.
- Added baseline-recommendation stability, recommendation frequencies, average scenario rank, sampled score-change ranges, and online weight statistics.
- Added the sensitivity command to the existing CLI while preserving validate and evaluate behavior.
- Added 9 analytical tests and 4 command-line integration tests.
- Updated the CI workflow to execute on feature branches and smoke-test sensitivity JSON output.
- An isolated local smoke test passed for deterministic seed behavior, normalized weight summaries, recommendation accounting, and parameter bounds.
- Full repository tests and GitHub Actions are pending for the corrected feature commit. No pass status is claimed yet.
- Published the assessment/roadmap, security policy, Dependabot configuration, and 0.2.0 development-version update in docs commit e465d65df3ecf89d15dff0c647247424dc7399ae. The main branch remains unchanged.


## Development branch: run provenance milestone (2026-12-28)

- Provenance implementation commit: f8f36339489344a9a27c50c9bccf031aff35771c
- Added upsel/provenance.py to hash the exact model file bytes and the exact rendered result text using SHA-256.
- Added a companion manifest with application version, UTC execution time, Python implementation/version/platform, command parameters, file basenames, and result destination/format.
- Added optional --manifest to evaluate and sensitivity; manifest paths are checked against the input and result path, and manifests are written atomically.
- Added 4 unit tests and 3 command-line integration tests for hash correctness, path privacy, stdout/file destinations, and collision rejection.
- Local isolated provenance helper checks passed. Full branch test results are awaiting GitHub Actions.


## Development branch: Pareto frontier milestone (2026-12-28)

- Added upsel/frontier.py to compute non-dominated scenarios across minimized annual cost and maximized composite-score improvement.
- Reports both the overall Pareto frontier and the budget-feasible frontier, with explicit dominator lists for every scenario.
- Preserves full-precision score deltas for dominance decisions and rounds only the displayed report values.
- Added tests for cost/score trade-offs, budget filtering, equal-cost and equal-score dominance, exact ties, and lower-is-better indicators.
- Added a CLI frontier command and integrated optional provenance manifests.
- CI now smoke-tests frontier output and its manifest.
- Full remote validation remains pending; no CI pass is claimed yet.
