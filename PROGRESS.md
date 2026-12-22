# UPSEL progress log

## Current status

The implementation, hardening improvements, tests, CI, and documentation are published on the default branch. Local validation passed, and GitHub Actions passed on both the latest hardening code commit and the schema-check workflow commit. The workflow performs a clean GitHub Actions checkout, install, tests, native build, and sample exports. A local git clone remains blocked by DNS, and the connected GitHub tools do not expose tag creation.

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
- [x] Sample model validation and JSON/CSV export smoke tests pass.
- [x] GitHub Actions run \`51087050107\` passed all five jobs on \`02057ddd8700c452b5cccae922d4986da3006e72\`.
- [x] GitHub Actions run \`51087146178\` passed all five jobs on \`b8efc2fec43a474a5bc59db4bafb7f890f77de6f\`.

## Published commits

- \`ce1628d4eec2f5977ebb420ee0b75d30ce32fbba\` — \`feat: implement urban policy scenario evaluation\`
- \`4d05f71b1bb6f419f0baf5c8de222165af80a221\` — \`build: add C++ score check and continuous integration\`
- \`0f392517af95a28e31210e731380de4f43d731b2\` — \`docs: document UPSEL usage and project status\`
- \`b4615dfb535fbb8b98d03557d25c36b26939a388\` — \`docs: record verified CI and completion status\`
- \`02057ddd8700c452b5cccae922d4986da3006e72\` — \`fix: harden policy validation and result exports\`
- \`b8efc2fec43a474a5bc59db4bafb7f890f77de6f\` — \`build: validate policy schema in continuous integration\`

## Decisions and constraints

- The GitHub connection confirms admin and push permission. The repository is public and the default branch is \`main\`.
- The connector supports file/commit operations but does not expose tag or release creation. A \`backup-before-agent\` branch was created as the available preservation mechanism; it is not represented as a Git tag.
- The connected GitHub integration cannot read branch-protection settings (GitHub returned 403 for that endpoint), so branch rules could not be independently inspected. The default branch updates were normal fast-forward updates; no force push or protection bypass was used.
- A local \`git clone\` attempt failed because this execution environment could not resolve \`github.com\`. GitHub Actions successfully checked out the published commits and completed installation, build, tests, and output checks, providing remote fresh-checkout verification.
- The project is a local CLI, not a web application. No hosting/deployment target or credentials exist in the repository, so no deployment is configured.
- No external runtime dependencies or paid services are required.

## Pending work

- [x] Confirm the pushed implementation and CI changes pass all five GitHub Actions jobs.
- [x] Verify a fresh remote checkout, installation, sample validation, Python tests, C++ build/tests, and JSON/CSV output through GitHub Actions.
- [ ] Run final GitHub Actions verification for the final documentation commit.
- [ ] Create the 0.1.1 release tag. The available GitHub connection has no tag/release write action; local git push is blocked by DNS.
