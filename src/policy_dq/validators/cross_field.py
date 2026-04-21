"""Cross-field validator."""

from __future__ import annotations

from policy_dq import PolicyDQError
from policy_dq.models import Rule, Violation

_OPERATORS = {
    "eq": lambda a, b: a == b,
    "ne": lambda a, b: a != b,
    "gt": lambda a, b: a > b,
    "gte": lambda a, b: a >= b,
    "lt": lambda a, b: a < b,
    "lte": lambda a, b: a <= b,
}


def validate_cross_field(records: list[dict], rule: Rule) -> list[Violation]:
    """Compare rule.field against compare_to field using the declared operator."""
    violations: list[Violation] = []

    operator = rule.params.get("operator")
    compare_to = rule.params.get("compare_to")

    # ✅ Validate params
    if not operator or not compare_to:
        raise PolicyDQError(
            f"Cross-field rule for '{rule.field}' must include 'operator' and 'compare_to'."
        )

    op_fn = _OPERATORS.get(operator)
    if op_fn is None:
        raise PolicyDQError(
            f"Unsupported operator '{operator}' in cross_field rule."
        )

    for idx, row in enumerate(records):
        # ✅ Check missing fields
        for field_name in (rule.field, compare_to):
            if field_name not in row:
                violations.append(
                    Violation(
                        rule_type=rule.rule_type,
                        field=field_name,
                        row_index=idx,
                        message=f"Cross-field rule references missing field '{field_name}'.",
                        severity=rule.severity,
                    )
                )
                break
        else:
            a_raw = row[rule.field]
            b_raw = row[compare_to]

            # ✅ Try numeric comparison first
            try:
                a = float(a_raw)
                b = float(b_raw)
            except (ValueError, TypeError):
                a = "" if a_raw is None else str(a_raw)
                b = "" if b_raw is None else str(b_raw)

            if not op_fn(a, b):
                violations.append(
                    Violation(
                        rule_type=rule.rule_type,
                        field=rule.field,
                        row_index=idx,
                        message=(
                            f"Cross-field check failed: '{rule.field}' ({a}) "
                            f"{operator} '{compare_to}' ({b})."
                        ),
                        severity=rule.severity,
                    )
                )

    return violations