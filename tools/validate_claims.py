#!/usr/bin/env python3
"""Validate repository Markdown wording against documented proof boundaries.

This validator performs deterministic textual checks only.

It does not:
- validate detection correctness
- validate telemetry truth
- validate field mappings
- validate evidence authenticity
- replace human review
"""
from __future__ import annotations

from pathlib import Path

IMPLEMENTATION_SCOPE = (
    "Deterministic textual validation only.",
    "Does not determine evidence truth.",
    "Does not validate detection logic.",
    "Does not validate telemetry correctness.",
    "Does not replace human review.",
)

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Finding:
    path: Path
    line: int
    rule_id: str
    severity: str
    message: str
    text: str


NEGATED = re.compile(r"\b(?:no|not|never|without|do not|does not|isn't|aren't|cannot|can't)\b", re.IGNORECASE)
REFERENCE_CONTEXT = re.compile(r"\b(?:not allowed|do not claim|does not claim|must not contain|blocked wording|failing:|rule ids?|description|regex|recommended fix)\b", re.IGNORECASE)
REFERENCE_SECTION = re.compile(r"^#{1,6}\s+.*(?:proof boundary|out of scope|required evidence before claims|not allowed|claim rules)", re.IGNORECASE)


def load_rules(root: Path) -> list[dict[str, str]]:
    spec_path = root / "docs" / "validator-spec.json"
    with spec_path.open(encoding="utf-8") as spec_file:
        spec = json.load(spec_file)
    if "rules" not in spec:
        raise ValueError("validator-spec.json does not contain a 'rules' section.")

    return spec["rules"]


def markdown_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target] if target.suffix.lower() in {".md", ".markdown"} else []
    return sorted(path for path in target.rglob("*") if path.is_file() and path.suffix.lower() in {".md", ".markdown"} and ".git" not in path.parts)


def is_documentation_of_rule(path: Path, line: str) -> bool:
    return path.name in {"proof-boundary-validator.md", "validator-spec.json", "public-safety.md"} or bool(REFERENCE_CONTEXT.search(line))


def has_negation_before_match(line: str, start: int) -> bool:
    return bool(NEGATED.search(line[:start]))

# PBV006 intentionally detects wording that conflates
# expected telemetry with observed repository evidence.
# It does not determine whether telemetry actually exists.

def telemetry_violation(line: str) -> bool:
    lowered = line.lower()
    if "expected" not in lowered:
        return False
    observed = any(term in lowered for term in ("observed", "recorded event", "runtime signal", "runtime event"))
    contrast = "expected versus observed" in lowered or ("expected" in lowered and "observed" in lowered and any(word in lowered for word in ("not", "separate", "distinct", "versus")))
    return observed and not contrast and "|" not in line

def validate_file(path: Path, rules: list[dict[str, str]]) -> list[Finding]:
    findings: list[Finding] = []
    seen: set[tuple[int, str]] = set()
    in_reference_section = False

    for line_number, line in enumerate(
        path.read_text(encoding="utf-8").splitlines(),
        start=1,
    ):
        if line.startswith("#"):
            in_reference_section = bool(REFERENCE_SECTION.search(line))

        if in_reference_section or is_documentation_of_rule(path, line):
            continue

        for rule in rules:
            if rule["rule_id"] == "PBV006":
                if telemetry_violation(line):
                    key = (line_number, rule["rule_id"])
                    if key not in seen:
                        seen.add(key)
                        findings.append(
                            Finding(
                                path,
                                line_number,
                                rule["rule_id"],
                                rule["severity"],
                                rule["description"],
                                line.strip(),
                            )
                        )
                continue

            regex = rule.get("regex")
            if not regex:
                continue

            for match in re.finditer(regex, line, re.IGNORECASE):
                if has_negation_before_match(line, match.start()):
                    continue

                key = (line_number, rule["rule_id"])
                if key in seen:
                    continue

                seen.add(key)
                findings.append(
                    Finding(
                        path,
                        line_number,
                        rule["rule_id"],
                        rule["severity"],
                        rule["description"],
                        line.strip(),
                    )
                )

    return findings

def repository_root(target: Path) -> Path:
    start = target if target.is_dir() else target.parent
    for directory in (start, *start.parents):
        if (directory / "docs" / "validator-spec.json").is_file():
            return directory
    raise FileNotFoundError("Could not find docs/validator-spec.json from the supplied path.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Markdown claims against repository proof boundaries.")
    parser.add_argument("path", type=Path, help="A Markdown file or repository directory to scan.")
    arguments = parser.parse_args()
    target = arguments.path.resolve()
    if not target.exists():
        parser.error(f"Path does not exist: {target}")
    try:
        rules = load_rules(repository_root(target))
    except (FileNotFoundError, json.JSONDecodeError) as error:
        parser.error(str(error))

    findings = [finding for file_path in markdown_files(target) for finding in validate_file(file_path, rules)]
    for finding in findings:
        print(f"{finding.path}:{finding.line}: {finding.severity.upper()} {finding.rule_id}: {finding.message}\n  {finding.text}")
    errors = sum(finding.severity == "error" for finding in findings)
    warnings = len(findings) - errors
    print(
        f"\nProof Boundary Validation Summary\n"
        f"---------------------------------\n"
        f"Files scanned : {len(markdown_files(target))}\n"
        f"Errors        : {errors}\n"
        f"Warnings      : {warnings}\n"
)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
