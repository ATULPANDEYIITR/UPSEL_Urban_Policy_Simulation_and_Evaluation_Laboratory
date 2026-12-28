# Security policy

## Scope

UPSEL is currently a local, file-driven command-line application. It does not expose a network service, authenticate users, store credentials, or connect to a hosted database. Its security posture must be reassessed before any API, web application, or multi-user deployment is introduced.

## Supported versions

The current development version is 0.2.0. Security fixes should be made against the active development branch and, where practical, backported to any maintained release branch.

## Reporting a vulnerability

Please do not publish an exploitable vulnerability or sensitive input file in a public issue. Use GitHub's private vulnerability reporting feature for this repository if it is enabled. Otherwise, contact the repository maintainer privately through the maintainer's GitHub profile and include a concise reproduction that excludes confidential data.

## Current safeguards and residual risks

- JSON objects reject duplicate keys and the model validator rejects unknown fields, invalid types, non-finite numbers, and out-of-range values.
- Result files are written through a temporary file and atomically replaced.
- CSV scenario names are prefixed when they begin with spreadsheet formula characters.
- The Python runtime has no third-party package dependencies.
- Input files and output files are handled using the current user's filesystem permissions. UPSEL does not encrypt them or implement access control.
- Users should not place personal, confidential, classified, or otherwise restricted information in models unless their storage and processing environment is approved for that data.
- The synthetic example is not a measured city dataset.
- The CLI should be run on trusted input files. A future hosted service will require request-size limits, resource limits, authentication, authorization, audit logging, and a formal data-retention design.

## Security checks

Changes should preserve the existing validation and export-safety tests. New parsers, import adapters, API endpoints, persistence, or deployment workflows must include threat analysis and targeted tests before they are considered production-ready.
