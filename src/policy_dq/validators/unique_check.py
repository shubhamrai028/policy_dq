"""Uniqueness validator."""

from __future__ import annotations

from collections import Counter

from policy_dq.models import Rule, Violation


def validate_unique(records: list[dict], rule: Rule) -> list[Violation]:
    """Field values must be unique across the entire dataset."""
    violations: list[Violation] = []

    # ✅ Count occurrences (ignore None values)
    values = [
        row[rule.field]
        for row in records
        if rule.field in row and row[rule.field] is not None
    ]

    counts = Counter(values)
    duplicates = {val for val, count in counts.items() if count > 1}

    if not duplicates:
        return violations

    # ✅ Second pass to generate violations
    for idx, row in enumerate(records):
        if rule.field not in row:
            continue

        value = row[rule.field]

        if value is None:
            continue  # ignore None values

        if value in duplicates:
            violations.append(
                Violation(
                    rule_type=rule.rule_type,
                    field=rule.field,
                    row_index=idx,
                    message=(
                        f"Field '{rule.field}' value '{value}' is not unique "
                        f"(appears {counts[value]} times)."
                    ),
                    severity=rule.severity,
                )
            )

    return violations