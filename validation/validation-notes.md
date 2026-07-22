# Validation Notes

## Candidate

Candidate 001 covers T1059.001 encoded PowerShell process creation with a higher-confidence network correlation expectation.

## Telemetry Source

Expected telemetry:

- Sysmon Event ID 1 process creation
- Sysmon Event ID 3 network connection
- ProcessGuid as the primary correlation key between process and network events

Observed repository-local telemetry:

- Pending. No public-safe repo-local event evidence is currently present in `main`.

## Expected Behavior

Process-only matches are expected to remain investigate tier.
Matches correlated with Sysmon Event ID 3 network activity by ProcessGuid within the documented candidate window are expected to be higher-confidence signal candidates until validation evidence supports stronger wording.

## Observed Fields

Pending. No observed repo-local fields are recorded in `main`.

Candidate branches that add detection artifacts should preserve this expected-versus-observed split when resolving validation-note conflicts.

## Sigma Mapping

Draft candidate mapping is under review. Repository-local validation remains pending.

## Splunk Translation Notes

Draft SPL translation is under review.
Placeholder index, sourcetype, and field mappings must be replaced with local mappings before use.
Repository-local Splunk validation remains pending.

## Sentinel Translation Notes

Draft KQL translation is under review.
Table and field names are connector-dependent assumptions until validated in a repository-local Sentinel context.
Repository-local Sentinel validation remains pending.

## Validation Result

Pending. No validation has been completed or claimed.

## Known Limits

- No repo-local validation is complete.
- No Atomic execution by this repo is claimed.
- No live Sentinel validation is claimed.
- No Splunk production operation is claimed.
- No runtime signal observed claim is made.
- No production readiness is claimed.
- No SOC deployment is claimed.
- No enterprise coverage is claimed.

## Public-Safe Claim

Allowed:

- A draft Candidate 001 branch contains Sigma, Splunk SPL, Sentinel KQL, and translation notes for review.

Blocked:

- No repo-local validation is complete.
- No Atomic execution by this repo is claimed.
- No live Sentinel validation is claimed.
- No Splunk production operation is claimed.
- No runtime signal is claimed as observed.
- No production readiness is claimed.
- No SOC deployment is claimed.
- No enterprise coverage is claimed.

