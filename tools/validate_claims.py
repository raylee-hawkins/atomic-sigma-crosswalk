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


@dataclass(frozen=True)
class Rule:
    rule_id: str
    category: str
    severity: str
    description: str
    regex: re.Pattern[str] | None = None
    heuristic: str | None = None


MARKDOWN_SUFFIXES = {".md", ".markdown"}
EXCLUDED_DIRECTORIES = {".git", ".tox", ".venv", "__pycache__", "venv"}
REQUIRED_RULE_KEYS = {"rule_id", "category", "severity", "description"}
ALLOWED_SEVERITIES = {"error", "warning"}
NEGATED = re.compile(
    r"(?:\b(?:no|never|isn't|aren't|cannot|can't)\b|"
    r"\b(?:do|does|did)\s+not\b|\bnot\b(?!\s+only\b))"
    r"(?:\s+\S+){0,4}\s*$",
    re.IGNORECASE,
)
CLAUSE_BOUNDARY = re.compile(
    r"(?:[.!?;,:]\s*|\b(?:and|or|but|however|yet|although|though)\b[\s,:-]*)",
    re.IGNORECASE,
)
REFERENCE_SCOPE_BOUNDARY = re.compile(
    r"(?:[.!?;,]\s*|\b(?:and|or|but|however|yet|although|though)\b[\s,:-]*)",
    re.IGNORECASE,
)
WITHOUT_SCOPE_BOUNDARY = re.compile(
    r"(?:[.!?;]\s*|\b(?:but|however|yet|although|though)\b[\s,:-]*)",
    re.IGNORECASE,
)
REFERENCE_CONTEXT = re.compile(
    r"\b(?:not allowed|must not contain|blocked wording|failing example|"
    r"rule ids?|recommended fix)\b[\s:—-]*(?:\S+\s+){0,4}$",
    re.IGNORECASE,
)
WITHOUT_GOVERNING_MATCH = re.compile(
    r"(?:\bwithout(?:\s+any)?\s*$|"
    r"\bwithout\s+(?:including|containing|exposing|publishing|revealing|"
    r"storing|recording|using)\b[^.!?;]*$)",
    re.IGNORECASE,
)
HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
REFERENCE_SECTION_TITLE = re.compile(
    r"\b(?:proof boundary|out of scope|required evidence before claims|"
    r"not allowed|blocked claims?|claim rules)\b",
    re.IGNORECASE,
)
TELEMETRY_CONTRAST = re.compile(
    r"\b(?:versus|vs\.?|separate|separately|distinct|distinguish|not|pending)\b",
    re.IGNORECASE,
)


def parse_rule_spec(spec: object) -> list[Rule]:
    if not isinstance(spec, dict):
        raise ValueError("validator-spec.json must contain a JSON object.")

    raw_rules = spec.get("rules")
    if not isinstance(raw_rules, list) or not raw_rules:
        raise ValueError("validator-spec.json must contain a non-empty 'rules' list.")

    rules: list[Rule] = []
    seen_rule_ids: set[str] = set()
    for index, raw_rule in enumerate(raw_rules, start=1):
        if not isinstance(raw_rule, dict):
            raise ValueError(f"Rule {index} must be a JSON object.")

        missing = REQUIRED_RULE_KEYS - raw_rule.keys()
        if missing:
            raise ValueError(
                f"Rule {index} is missing required fields: {', '.join(sorted(missing))}."
            )

        values: dict[str, str] = {}
        for key in REQUIRED_RULE_KEYS:
            value = raw_rule[key]
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Rule {index} field '{key}' must be a non-empty string.")
            values[key] = value.strip()

        rule_id = values["rule_id"]
        if rule_id in seen_rule_ids:
            raise ValueError(f"Duplicate rule_id: {rule_id}.")
        seen_rule_ids.add(rule_id)

        severity = values["severity"].lower()
        if severity not in ALLOWED_SEVERITIES:
            raise ValueError(
                f"Rule {rule_id} has unsupported severity '{values['severity']}'."
            )

        regex_text = raw_rule.get("regex")
        heuristic = raw_rule.get("heuristic")
        if (regex_text is None) == (heuristic is None):
            raise ValueError(
                f"Rule {rule_id} must define exactly one of 'regex' or 'heuristic'."
            )

        compiled_regex: re.Pattern[str] | None = None
        if regex_text is not None:
            if not isinstance(regex_text, str) or not regex_text:
                raise ValueError(f"Rule {rule_id} field 'regex' must be a non-empty string.")
            try:
                compiled_regex = re.compile(regex_text, re.IGNORECASE)
            except re.error as error:
                raise ValueError(f"Rule {rule_id} has an invalid regex: {error}.") from error

        if heuristic is not None:
            if not isinstance(heuristic, str) or not heuristic.strip():
                raise ValueError(
                    f"Rule {rule_id} field 'heuristic' must be a non-empty string."
                )
            if rule_id != "PBV006":
                raise ValueError(f"Rule {rule_id} uses an unsupported heuristic.")

        rules.append(
            Rule(
                rule_id=rule_id,
                category=values["category"],
                severity=severity,
                description=values["description"],
                regex=compiled_regex,
                heuristic=heuristic.strip() if isinstance(heuristic, str) else None,
            )
        )

    return rules


def load_rules(root: Path) -> list[Rule]:
    spec_path = root / "docs" / "validator-spec.json"
    with spec_path.open(encoding="utf-8") as spec_file:
        spec = json.load(spec_file)
    return parse_rule_spec(spec)


def markdown_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target] if target.suffix.lower() in MARKDOWN_SUFFIXES else []
    return sorted(
        path
        for path in target.rglob("*")
        if path.is_file()
        and path.suffix.lower() in MARKDOWN_SUFFIXES
        and not EXCLUDED_DIRECTORIES.intersection(path.parts)
    )


def is_documentation_of_rule(path: Path) -> bool:
    return path.name in {"proof-boundary-validator.md", "public-safety.md"}


def prefix_since_boundary(
    line: str, start: int, boundary_pattern: re.Pattern[str]
) -> str:
    prefix = line[:start]
    clause_start = 0
    for boundary in boundary_pattern.finditer(prefix):
        clause_start = boundary.end()
    return prefix[clause_start:]


def has_negation_before_match(line: str, start: int) -> bool:
    prefix = line[:start]
    local_prefix = prefix_since_boundary(line, start, CLAUSE_BOUNDARY)
    without_prefix = prefix_since_boundary(line, start, WITHOUT_SCOPE_BOUNDARY)
    return bool(
        NEGATED.search(local_prefix)
        or WITHOUT_GOVERNING_MATCH.search(without_prefix)
    )


def has_reference_context_before_match(line: str, start: int) -> bool:
    local_prefix = prefix_since_boundary(line, start, REFERENCE_SCOPE_BOUNDARY)
    return bool(REFERENCE_CONTEXT.search(local_prefix))


# PBV006 intentionally detects wording that conflates
# expected telemetry with observed repository evidence.
# It does not determine whether telemetry actually exists.

def telemetry_violation(line: str) -> bool:
    lowered = line.lower()
    if "expected" not in lowered:
        return False
    observed = any(
        term in lowered
        for term in ("observed", "recorded event", "runtime signal", "runtime event")
    )
    if not observed:
        return False

    stripped = line.strip()
    if stripped.startswith("|") and stripped.endswith("|"):
        cells = {cell.strip().lower() for cell in stripped.strip("|").split("|")}
        if "expected" in cells and "observed" in cells:
            return False

    return not bool(TELEMETRY_CONTRAST.search(line))


def validate_file(path: Path, rules: list[Rule]) -> list[Finding]:
    findings: list[Finding] = []
    seen: set[tuple[int, str]] = set()
    reference_level: int | None = None

    for line_number, line in enumerate(
        path.read_text(encoding="utf-8").splitlines(),
        start=1,
    ):
        heading = HEADING.match(line)
        if heading:
            level = len(heading.group(1))
            if reference_level is not None and level <= reference_level:
                reference_level = None
            if REFERENCE_SECTION_TITLE.search(heading.group(2)):
                reference_level = level

        if reference_level is not None or is_documentation_of_rule(path):
            continue

        for rule in rules:
            if rule.rule_id == "PBV006":
                if telemetry_violation(line):
                    key = (line_number, rule.rule_id)
                    if key not in seen:
                        seen.add(key)
                        findings.append(
                            Finding(
                                path,
                                line_number,
                                rule.rule_id,
                                rule.severity,
                                rule.description,
                                line.strip(),
                            )
                        )
                continue

            if rule.regex is None:
                continue

            for match in rule.regex.finditer(line):
                if has_negation_before_match(
                    line, match.start()
                ) or has_reference_context_before_match(line, match.start()):
                    continue

                key = (line_number, rule.rule_id)
                if key in seen:
                    continue

                seen.add(key)
                findings.append(
                    Finding(
                        path,
                        line_number,
                        rule.rule_id,
                        rule.severity,
                        rule.description,
                        line.strip(),
                    )
                )

    return findings


def display_path(path: Path, root: Path) -> Path:
    try:
        return path.relative_to(root)
    except ValueError:
        return path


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
        root = repository_root(target)
        rules = load_rules(root)
    except (FileNotFoundError, OSError, ValueError, json.JSONDecodeError) as error:
        parser.error(str(error))

    files = markdown_files(target)
    try:
        findings = [
            finding
            for file_path in files
            for finding in validate_file(file_path, rules)
        ]
    except (OSError, UnicodeError) as error:
        print(f"Unable to scan Markdown: {error}", file=sys.stderr)
        return 2

    for finding in findings:
        print(
            f"{display_path(finding.path, root)}:{finding.line}: "
            f"{finding.severity.upper()} {finding.rule_id}: {finding.message}\n"
            f"  {finding.text}"
        )
    errors = sum(finding.severity == "error" for finding in findings)
    warnings = sum(finding.severity == "warning" for finding in findings)
    print(
        f"\nProof Boundary Validation Summary\n"
        f"---------------------------------\n"
        f"Files scanned : {len(files)}\n"
        f"Errors        : {errors}\n"
        f"Warnings      : {warnings}\n"
    )
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
