# Detection Specification

## Purpose

This document defines the minimum engineering specification required before a detection candidate can enter implementation and validation.

Rather than describing a specific detection, this specification defines the information every detection candidate must provide to ensure consistency, traceability, validation readiness, and cross-platform translation.

The Detection Specification serves as the engineering contract between candidate intake, detection implementation, validation, and future automation.

---

# Required Detection Components

Every detection candidate must define the following components before implementation begins.

| Component | Required | Description |
|-----------|----------|-------------|
| Candidate Identifier | Yes | Unique identifier for the detection candidate. |
| ATT&CK Mapping | Yes | Primary ATT&CK technique(s) addressed. |
| Detection Objective | Yes | Security behavior being detected. |
| Detection Hypothesis | Yes | Expected adversary behavior. |
| Telemetry Requirements | Yes | Required log sources and event coverage. |
| Required Fields | Yes | Fields necessary to evaluate the detection. |
| Correlation Strategy | Conditional | Required when multiple events are evaluated together. |
| Detection Logic | Yes | Platform-independent detection logic. |
| Translation Targets | Yes | Platforms the detection will support. |
| Validation Strategy | Yes | Method used to evaluate correctness. |
| Evidence Requirements | Yes | Artifacts required to support validation claims. |
| Assumptions | Yes | Explicit engineering assumptions. |
| Known Limitations | Yes | Documented detection boundaries. |

---

# Detection Lifecycle Requirements

Every detection candidate progresses through the following engineering stages:

1. Candidate Intake
2. Telemetry Analysis
3. Detection Design
4. Platform Translation
5. Validation
6. Evidence Capture
7. Peer Review
8. Merge

Candidates must satisfy the requirements of each stage before progressing.

---

# Detection Metadata

Each candidate should record the following metadata.

| Field | Description |
|-------|-------------|
| Candidate ID | Repository identifier |
| ATT&CK Technique | Primary ATT&CK mapping |
| Detection Name | Human-readable title |
| Author(s) | Detection contributors |
| Status | Current lifecycle stage |
| Created | Initial creation date |
| Last Updated | Most recent engineering update |
| Validation Status | Current validation maturity |
| Platforms | Supported detection platforms |

---

# Telemetry Requirements

Each detection should explicitly document:

- Required telemetry sources
- Event identifiers
- Required fields
- Correlation identifiers
- Timestamp assumptions
- Telemetry limitations
- Schema dependencies

---

# Correlation Requirements

When applicable, detections should define:

- Correlation entities
- Join field(s)
- Correlation window
- Event ordering assumptions
- Minimum event count
- Confidence implications

Standalone detections should explicitly state that no event correlation is required.

---

# Translation Requirements

Platform translations should preserve the original detection intent while documenting platform-specific implementation differences.

Supported translations may include:

- Sigma
- Splunk SPL
- Microsoft Sentinel KQL

Additional platforms may be added as repository support expands.

---

# Validation Requirements

Validation documentation should include:

- Expected behavior
- Observed behavior
- Validation method
- False positives
- False negatives
- Validation evidence
- Remaining validation gaps

Validation claims must always be supported by repository evidence.

---

# Engineering Principles

Every detection should:

- Be reproducible.
- Be measurable.
- Be evidence-backed.
- Clearly define assumptions.
- Preserve public-safe boundaries.
- Avoid unsupported claims.
- Separate detection logic from correlation logic.
- Preserve platform-independent intent across translations.

---

# Future Automation

This specification is intentionally structured so future automation can validate candidate completeness before implementation.

Future tooling may use this specification to:

- verify required metadata
- validate lifecycle progression
- identify missing engineering artifacts
- measure validation maturity
- generate implementation scaffolding
