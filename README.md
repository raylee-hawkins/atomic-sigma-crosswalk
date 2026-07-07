# Atomic Sigma Crosswalk

This repository is a minimal public-safe collaboration lab for documenting one small detection translation path:

Atomic Red Team-style telemetry -> Sigma rule -> Splunk SPL -> Microsoft Sentinel KQL -> validation notes.

## Purpose

The purpose is to preserve a clear, reviewable translation workflow for one future collaborator-provided candidate. It is not a production detection package and does not claim coverage of any enterprise environment.

## Collaboration Roles

- Raylee: repo scaffold, public-safe documentation boundaries, translation notes.
- Bobby: first ATT&CK / Atomic candidate and telemetry context.

## Proof Boundary

This repo is scaffold-only until candidate content is merged with supporting public-safe review context.

The repo does not claim:

- production readiness
- live SOC validation
- enterprise coverage
- completed detection engineering
- successful Atomic test execution
- working Splunk or Sentinel detections
- correctness of any Sigma rule

No private, customer, or sensitive data belongs in this repository.

## Current Status

Candidate 001 is in draft review. Repository-local validation remains pending.

Open pull requests may contain draft Sigma, Splunk SPL, Microsoft Sentinel KQL, workflow, and validation-note updates for review.
Those pull requests do not prove detection correctness, repo-local validation, Atomic execution by this repo, live Sentinel validation, Splunk production operation, runtime signal, SOC deployment, enterprise coverage, or production readiness.

## Documentation

* [Workflow](docs/workflow.md)
* [Validation Plan](docs/validation-plan.md)
* [Field Mapping](docs/field-mapping.md)
* [Public Safety](docs/public-safety.md)

## License

This project is licensed under the MIT License.
