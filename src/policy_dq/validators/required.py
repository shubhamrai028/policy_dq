"""Required field validator."""

from __future__ import annotations

from policy_dq.models import Rule, Violation


def validate_required(records: list[dict], rule: Rule) -> list[Violation]:
    """Field must exist in the row and must not be empty."""
    violations: list[Violation] = []

    for idx, row in enumerate(records):
        value = row.get(rule.field)

        # Missing OR empty string (after stripping whitespace)
        if value is None or (isinstance(value, str) and not value.strip()):
            violations.append(
                Violation(
                    rule_type=rule.rule_type,
                    field=rule.field,
                    row_index=idx,
                    message=f"Field '{rule.field}' is required but missing or empty.",
                    severity=rule.severity,
                )
            )

    return violations