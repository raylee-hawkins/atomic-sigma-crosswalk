# Proof-Boundary Validator

## Purpose

The proof-boundary validator checks repository Markdown content for wording that exceeds this repository's documented evidence, validation, workflow, and public-safety boundaries. It is a wording guardrail: it does not establish that a detection is correct, that telemetry exists, or that validation occurred.

Before scanning, the validator checks that every configured rule has a unique ID, a supported severity, required metadata, and exactly one valid regular expression or supported heuristic.

## Repository Invariants

1. This is a public-safe, narrow collaboration lab, not a production detection package or enterprise-coverage claim.
2. Candidate content is scoped to one ATT&CK technique, one Atomic candidate, one Sigma rule, one Splunk SPL translation, one Microsoft Sentinel KQL translation, and one validation note.
3. Claims must be tied to evidence included in the repository. Validation and detection claims require the specific repository-local evidence described in `docs/validation-plan.md`.
4. Public material must not include private or customer data, raw sensitive telemetry, secrets, credentials, real internal hostnames, unredacted screenshots, or unapproved lab IP addresses.
5. Expected behavior and expected findings are plans or hypotheses; they are not observed telemetry. Observed behavior requires validation evidence.
6. Field mappings, log sources, platform tables, indexes, sourcetypes, lab IPs, and normalization details remain assumptions until repository evidence supports them.
7. Candidate sequencing follows the documented repository workflow and review process. The validator enforces documented workflow boundaries but does not redefine workflow policy.
8. No stage is considered complete until the related repository evidence is present and reviewed.

## Validation Categories

| Category | Scope |
|---|---|
| `public_claim` | Unsupported production, coverage, completion, correctness, and execution claims. |
| `platform_claim` | Unsupported claims for Splunk, Sentinel, or Sigma. |
| `telemetry_boundary` | Expected versus observed telemetry and unsupported runtime-signal assertions. |
| `public_safety` | Sensitive public content and repo-local evidence boundary. |
| `workflow_sequence` | Claims that bypass required candidate, evidence, review, or merge ordering. |
| `field_mapping` | Unsubstantiated mapping or deployment assumptions. |

## Claim Taxonomy

Examples of acceptable present-tense wording include: “A public personal GitHub repo exists for a public-safe detection translation collaboration” and “A public-safe repo skeleton was created for a future detection translation collaboration.” Future-oriented wording such as “proposed,” “draft,” “expected,” “pending,” “to map later,” and “requires evidence” is also acceptable when it does not assert completion.

Blocked wording includes production readiness, SOC deployment or live SOC validation, enterprise coverage, completed detection engineering, successful Atomic execution, working Splunk or Sentinel detections, Sigma correctness, and completed validation without required evidence.

## Severity Levels

| Severity | Meaning |
|---|---|
| `error` | A public-proof, public-safety, or workflow-ordering violation; CI fails. |
| `warning` | Ambiguous assertion requiring human review; CI reports it but does not fail solely for warnings. |

## Rule IDs

| Rule | Category | Severity | Summary |
|---|---|---|---|
| `PBV001` | public_claim | error | Blocks production-readiness claims. |
| `PBV002` | public_claim | error | Blocks enterprise coverage and SOC-deployment claims. |
| `PBV003` | public_claim | error | Blocks completed detection-engineering claims. |
| `PBV004` | public_claim | error | Blocks Atomic execution claims without repo-local evidence. |
| `PBV005` | platform_claim | error | Blocks claims that Splunk, Sentinel, or Sigma work or are correct. |
| `PBV006` | telemetry_boundary | error | Blocks observed/runtime telemetry claims stated as expected behavior. |
| `PBV007` | public_claim | error | Blocks completed-validation wording without repository evidence. |
| `PBV008` | public_safety | error | Blocks private, customer, raw-sensitive, secret, credential, internal-hostname, and unredacted public content. |
| `PBV009` | field_mapping | warning | Flags hardcoded deployment assumptions unsupported by documented mappings. |
| `PBV010` | workflow_sequence | error | Blocks review/merge claims that omit required evidence or human review. |
| `PBV011` | platform_claim | error | Blocks live Sentinel validation wording without evidence. |

## Rule Source Traceability

Each automated rule should be traceable to an existing repository document. The validator implements documented repository policy rather than introducing new policy.

| Rule | Primary Repository Source |
|---|---|
| PBV001 | Repository documentation governing public-proof boundaries and production-readiness claims. |
| PBV002 | Repository documentation governing enterprise coverage and deployment boundaries. |
| PBV003 | Repository documentation describing review-only collaboration scope. |
| PBV004 | `docs/validation-plan.md` |
| PBV005 | Repository documentation describing draft translation boundaries. |
| PBV006 | `validation/validation-notes.md` |
| PBV007 | `docs/validation-plan.md` |
| PBV008 | Repository public-safety documentation. |
| PBV009 | `docs/field-mapping.md` |
| PBV010 | Repository workflow documentation. |
| PBV011 | `docs/validation-plan.md` |

## Examples

Passing:

```text
Expected telemetry: Sysmon process and network events should share ProcessGuid.
The Splunk translation is drafted; field mappings require review.
Validation is pending and no validation has been completed or claimed.
```

Failing:

```text
This detection is production ready.
Splunk production coverage is complete.
Expected telemetry contains observed runtime events.
The candidate was merged before peer review.
```

## Run Locally

From the repository root:

~~~text
python -B -m unittest discover -s tools -p "test_*.py" -v
python -B tools/validate_claims.py .
~~~

The unit tests cover unsafe positive claims, clause-scoped negation, reference-section handling, expected-versus-observed telemetry wording, and malformed rule specifications. CI runs the tests before scanning repository Markdown.

## Limits

The validator:

- scans Markdown wording only
- does not inspect Sigma, SPL, or KQL semantics
- does not authenticate evidence
- does not establish that telemetry exists
- does not replace technical or human review

## Extensibility

Rules live in `docs/validator-spec.json`. Additions must cite a repository document, use a unique explicit ID, use a supported severity, and distinguish automated textual checks from matters requiring human evidence review. The validator deliberately avoids validating detection logic, query syntax, field availability, or the truth of evidence.
