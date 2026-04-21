"""Regex validator."""

from __future__ import annotations

import re

from policy_dq import PolicyDQError
from policy_dq.models import Rule, Violation


def validate_regex(records: list[dict], rule: Rule) -> list[Violation]:
    """Field value must match the declared regex pattern."""
    violations: list[Violation] = []

    pattern_str = rule.params.get("pattern")
    if not pattern_str:
        raise PolicyDQError(
            f"Missing 'pattern' in regex rule for field '{rule.field}'."
        )

    try:
        pattern = re.compile(pattern_str)
    except re.error as exc:
        raise PolicyDQError(
            f"Invalid regex pattern '{pattern_str}' for field '{rule.field}': {exc}"
        ) from exc

    for idx, row in enumerate(records):
        if rule.field not in row:
            continue  # handled by required validator

        raw_value = row[rule.field]
        value = "" if raw_value is None else str(raw_value)

        if not pattern.fullmatch(value):
            violations.append(
                Violation(
                    rule_type=rule.rule_type,
                    field=rule.field,
                    row_index=idx,
                    message=(
                        f"Field '{rule.field}' value '{value}' "
                        f"does not match pattern '{pattern.pattern}'."
                    ),
                    severity=rule.severity,
                )
            )

    return violations