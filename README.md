# Atomic Sigma Crosswalk

This repository is a minimal public-safe collaboration lab for documenting one small detection translation path:

Atomic Red Team-style telemetry -> Sigma rule -> Splunk SPL -> Microsoft Sentinel KQL -> validation notes.

## Purpose

The purpose is to preserve a clear, reviewable translation workflow for the first collaborator-provided candidate. It is not a production detection package and does not claim coverage of any enterprise environment.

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

See `workflow/candidate-registry.md` for the authoritative candidate registry and review status.

Open pull requests may contain draft Sigma, Splunk SPL, Microsoft Sentinel KQL, workflow, and validation-note updates for review.
Those pull requests are review material only.
No detection correctness or repo-local validation is proven.
No Atomic execution by this repo is claimed.
No live Sentinel validation is claimed.
No Splunk production operation or runtime signal is claimed.
No SOC deployment is claimed.
No enterprise coverage is claimed.
No production readiness is claimed.

## Documentation

* [Workflow](docs/workflow.md)
* [Validation Plan](docs/validation-plan.md)
* [Field Mapping](docs/field-mapping.md)
* [Public Safety](docs/public-safety.md)
* [Proof-Boundary Validator](docs/proof-boundary-validator.md)

## Local Validation

Run the deterministic validator regression suite and repository wording scan:

~~~text
python -B -m unittest discover -s tools -p "test_*.py" -v
python -B tools/validate_claims.py .
~~~

These checks validate the wording guardrail and its regression contract. They do not establish detection correctness, telemetry availability, query correctness, runtime execution, or public-proof status.

## License

This project is licensed under the MIT License.
