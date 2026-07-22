# Detection Candidate Registry

## Purpose

This registry tracks the lifecycle of every detection candidate developed within this repository.

Each candidate should enter the engineering workflow through this registry before implementation begins. The registry provides a single location for tracking ownership, engineering status, validation maturity, and supporting evidence across all detection candidates.

---

# Candidate Lifecycle

Backlog
→ Intake
→ Telemetry Analysis
→ Detection Design
→ Platform Translation
→ Validation
→ Evidence Capture
→ Peer Review
→ Merged
→ Archived

---

# Candidate Status Legend

| Status | Meaning |
|----------|---------|
| Backlog | Candidate identified but not started |
| Intake | Candidate selected and ATT&CK mapping defined |
| Telemetry | Required telemetry under analysis |
| Design | Detection logic being designed |
| Translation | Sigma and platform translations in progress |
| Validation | Validation activities underway |
| Draft review | Draft candidate PR exists but is not ready for merge |
| Review | Awaiting peer review |
| Merged | Merged into main |
| Archived | No longer actively maintained |

---

# Candidate Registry

| Candidate | ATT&CK Technique | Detection Focus | Platforms | Validation | Owner(s) | Status |
|------------|------------------|-----------------|-----------|------------|----------|--------|
| Candidate #1 | T1059.001 | Encoded PowerShell Process Creation with C2 Correlation Context | Sigma • Splunk • Sentinel | Repo-local validation pending | Bobby / Raylee | Draft review |
| Candidate #2 | — | — | — | — | — | Backlog |
| Candidate #3 | — | — | — | — | — | Backlog |
| Candidate #4 | — | — | — | — | — | Backlog |

---

# Engineering Notes

Each candidate should include:

- ATT&CK mapping
- Detection hypothesis
- Required telemetry
- Translation artifacts
- Validation status
- Supporting evidence
- Public-safe documentation
- Review history

The Candidate Registry serves as the entry point for all future detection engineering work.
