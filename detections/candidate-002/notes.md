# Notes

## Behavior Summary

This detection identifies process creation where `schtasks.exe` is used to create a scheduled task configured to execute PowerShell with command line characteristics commonly associated with suspicious execution.

The detection is limited to process creation telemetry and does not attempt to determine whether the scheduled task subsequently executes.

---

## Detection Scope

This Sigma rule detects process creation associated with scheduled task creation.

It does not:

- Verify successful task registration.
- Confirm subsequent task execution.
- Correlate related process activity.
- Correlate network activity.
- Assess execution outcome.

These activities are outside the scope of this artifact.

---

## Telemetry Requirements

Required telemetry:

- Sysmon Event ID 1
- Process Image
- CommandLine
- ParentImage
- ParentCommandLine
- ProcessGuid
- User

The quality and completeness of available telemetry may affect detection coverage.

---

## Detection Logic

The detection requires:

- `schtasks.exe`
- `/create`
- PowerShell (`powershell` or `pwsh`)

and at least one of:

- Encoded PowerShell arguments
- PowerShell no profile arguments
- Hidden window execution arguments

The detection logic represents the implemented Sigma matching behavior only.

---

## Correlation Boundary

This artifact intentionally detects process creation only.

Correlation with additional telemetry, including scheduled task registration events, subsequent process execution, or network activity, is outside the scope of this Sigma rule.

Platform specific implementations may extend this logic where additional telemetry and correlation capabilities are available.

---

## False Positive Considerations

Legitimate activity may include:

- Administrative automation
- Enterprise software deployment
- System management frameworks
- Scheduled maintenance tasks

Operational tuning should be based on deployment-specific telemetry.

---

## Repository Evidence

This repository currently provides the detection implementation.

Repository-local validation for this candidate remains pending.

No live SIEM validation or production deployment is claimed by this artifact.

---

## Validation Status

Current status:

- Detection implementation: Complete
- Platform translations: In progress
- Repository-local validation: Pending
- Production validation: Not claimed

---

## ATT&CK Mapping

Primary Technique:

- T1053.005 – Scheduled Task

Associated Behavior:

- T1059.001 – PowerShell

These mappings describe the intended adversary behavior represented by the detection logic and do not imply validated coverage.

---

## Translation Considerations

Platform translations should preserve the detection intent while documenting implementation differences introduced by platform-specific telemetry schemas or query capabilities.

Where correlation is introduced by a platform implementation, it should be documented independently from this Sigma artifact.