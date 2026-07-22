# Telemetry Capability Matrix

## Purpose

This document captures telemetry capabilities, field availability, correlation identifiers, and known platform considerations used throughout the detection engineering workflow.

Rather than documenting individual detections, this matrix documents the telemetry landscape available to detection authors before implementation begins.

It should be updated whenever a new telemetry source, platform, or field mapping is introduced.

---

# Engineering Principles

- Detection logic should be driven by available telemetry.
- Correlation depends on reliable join fields.
- Platform translations should preserve detection intent while accounting for schema differences.
- Validation should confirm telemetry assumptions before production claims are made.

---

# Telemetry Capability Matrix

| Platform | Primary Source | Process Creation | Network Activity | Parent Process | Primary Timestamp | Preferred Join Field | Translation Status | Notes |
|-----------|----------------|------------------|------------------|----------------|-------------------|----------------------|--------------------|-------|
| Sigma | Generic abstraction | Depends on backend | Depends on backend | Depends on backend | Platform dependent | Platform dependent | Native | Vendor-neutral detection format. |
| Sysmon | Event ID 1 / Event ID 3 | Yes | Yes | Yes | UtcTime | ProcessGuid | Reference telemetry | Reference telemetry for Candidate #1; observed repo-local telemetry remains pending. |
| Splunk | Indexed Windows telemetry | Yes | Yes | Yes | _time | ProcessGuid | Draft | Field names depend on ingestion pipeline. |
| Microsoft Sentinel | SysmonEvent or SecurityEvent | Yes | Yes | Yes | TimeGenerated | ProcessGuid | Draft | Table names depend on connector configuration. |

---

# Correlation Guidance

| Correlation | Preferred Field | Confidence | Notes |
|-------------|-----------------|------------|-------|
| Process → Network | ProcessGuid | High | Preferred correlation used in Candidate #1. |
| Parent → Child Process | ParentProcessGuid | High | Use where available. |
| Host Correlation | Computer | Medium | Suitable when stronger identifiers are unavailable. |
| User Correlation | User / Account | Medium | May introduce collisions in shared environments. |
| Time Window | Timestamp | Context dependent | Should complement—not replace—entity correlation. |

---

# Known Platform Considerations

## Sigma

- Abstract detection language.
- Backend specific field mappings required.
- Translation required before execution.

---

## Sysmon

- Rich Windows endpoint telemetry.
- ProcessGuid provides high-fidelity correlation.
- Event coverage depends on Sysmon configuration.

---

## Splunk

- Field availability depends on parsing and ingestion.
- Timestamp uses `_time`.
- Sourcetypes vary between deployments.

---

## Microsoft Sentinel

- Connector configuration affects table names.
- Sysmon data may appear in different tables.
- Timestamp uses `TimeGenerated`.

---

# Engineering Notes

Telemetry capability should be verified before detection implementation begins.

When assumptions change, update this document before modifying detection logic so future candidates inherit the latest platform knowledge.
