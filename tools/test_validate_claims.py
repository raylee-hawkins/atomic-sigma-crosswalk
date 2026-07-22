#!/usr/bin/env python3
"""Regression tests for the deterministic proof-boundary validator."""

from __future__ import annotations

import unittest
from pathlib import Path
from unittest.mock import patch

from validate_claims import Rule, parse_rule_spec, validate_file


def regex_rule(regex: str, *, rule_id: str = "PBV001") -> Rule:
    return parse_rule_spec(
        {
            "rules": [
                {
                    "rule_id": rule_id,
                    "category": "public_claim",
                    "severity": "error",
                    "description": "Test rule.",
                    "regex": regex,
                }
            ]
        }
    )[0]


def telemetry_rule() -> Rule:
    return parse_rule_spec(
        {
            "rules": [
                {
                    "rule_id": "PBV006",
                    "category": "telemetry_boundary",
                    "severity": "error",
                    "description": "Expected and observed telemetry must remain distinct.",
                    "heuristic": "Test heuristic.",
                }
            ]
        }
    )[0]


def findings_for(text: str, rule: Rule):
    with patch.object(Path, "read_text", return_value=text):
        return validate_file(Path("sample.md"), [rule])


class NegationScopeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.rule = regex_rule(r"\bproduction[- ]ready\b")

    def test_blocks_positive_claim(self) -> None:
        findings = findings_for("This detection is production ready.", self.rule)
        self.assertEqual(["PBV001"], [finding.rule_id for finding in findings])

    def test_allows_same_clause_negation(self) -> None:
        self.assertEqual(
            [], findings_for("This detection is not production ready.", self.rule)
        )

    def test_unrelated_negation_does_not_hide_later_claim(self) -> None:
        findings = findings_for(
            "No validation evidence exists, but this detection is production ready.",
            self.rule,
        )
        self.assertEqual(1, len(findings))

    def test_unrelated_negation_joined_by_and_does_not_hide_claim(self) -> None:
        findings = findings_for(
            "No validation evidence exists, and this detection is production ready.",
            self.rule,
        )
        self.assertEqual(1, len(findings))

    def test_without_evidence_does_not_hide_claim(self) -> None:
        findings = findings_for(
            "Without evidence, this detection is production ready.",
            self.rule,
        )
        self.assertEqual(1, len(findings))

    def test_reference_wording_does_not_exempt_separate_claim(self) -> None:
        findings = findings_for(
            "This repo does not claim live validation, but this detection is production ready.",
            self.rule,
        )
        self.assertEqual(1, len(findings))

    def test_negation_that_governs_claim_is_allowed(self) -> None:
        self.assertEqual(
            [],
            findings_for(
                "This repo does not claim this detection is production ready.",
                self.rule,
            ),
        )

    def test_not_only_is_not_treated_as_negation(self) -> None:
        findings = findings_for(
            "This detection is not only production ready but broadly deployable.",
            self.rule,
        )
        self.assertEqual(1, len(findings))

    def test_without_including_governs_sensitive_material(self) -> None:
        rule = regex_rule(r"\bprivate data\b", rule_id="PBV008")
        self.assertEqual(
            [],
            findings_for(
                "The workflow is documented without including private data.",
                rule,
            ),
        )

    def test_without_including_does_not_reach_across_but_clause(self) -> None:
        findings = findings_for(
            "The note omits data without including secrets, but it is production ready.",
            self.rule,
        )
        self.assertEqual(1, len(findings))


class ReferenceSectionTests(unittest.TestCase):
    def test_nearby_reference_label_is_ignored(self) -> None:
        rule = regex_rule(r"\bproduction[- ]ready\b")
        self.assertEqual([], findings_for("Not allowed: production ready.", rule))

    def test_unrelated_reference_label_does_not_hide_later_claim(self) -> None:
        rule = regex_rule(r"\bproduction[- ]ready\b")
        findings = findings_for(
            "Blocked wording, but this detection is production ready.",
            rule,
        )
        self.assertEqual(1, len(findings))

    def test_nested_reference_content_is_ignored_until_peer_heading(self) -> None:
        rule = regex_rule(r"\bproduction[- ]ready\b")
        text = (
            "# Proof Boundary\n"
            "## Blocked wording\n"
            "This detection is production ready.\n"
            "# Current implementation\n"
            "This detection is production ready.\n"
        )
        findings = findings_for(text, rule)
        self.assertEqual([5], [finding.line for finding in findings])


class TelemetryBoundaryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.rule = telemetry_rule()

    def test_flags_expected_wording_that_asserts_observation(self) -> None:
        findings = findings_for(
            "Expected telemetry contains observed runtime events.", self.rule
        )
        self.assertEqual(1, len(findings))

    def test_allows_explicit_expected_observed_contrast(self) -> None:
        self.assertEqual(
            [],
            findings_for(
                "Expected and observed telemetry are documented separately.",
                self.rule,
            ),
        )

    def test_allows_expected_observed_table_header(self) -> None:
        self.assertEqual(
            [], findings_for("| Test | Expected | Observed | Status |", self.rule)
        )


class RuleSpecTests(unittest.TestCase):
    def test_rejects_duplicate_rule_ids(self) -> None:
        raw_rule = {
            "rule_id": "PBV001",
            "category": "public_claim",
            "severity": "error",
            "description": "Test rule.",
            "regex": "claim",
        }
        with self.assertRaisesRegex(ValueError, "Duplicate rule_id"):
            parse_rule_spec({"rules": [raw_rule, raw_rule.copy()]})

    def test_rejects_invalid_regex(self) -> None:
        with self.assertRaisesRegex(ValueError, "invalid regex"):
            regex_rule("[")

    def test_rejects_unsupported_severity(self) -> None:
        with self.assertRaisesRegex(ValueError, "unsupported severity"):
            parse_rule_spec(
                {
                    "rules": [
                        {
                            "rule_id": "PBV999",
                            "category": "public_claim",
                            "severity": "notice",
                            "description": "Test rule.",
                            "regex": "claim",
                        }
                    ]
                }
            )


if __name__ == "__main__":
    unittest.main()
