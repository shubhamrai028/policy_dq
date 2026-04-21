"""Range validator."""

from __future__ import annotations

from policy_dq import PolicyDQError
from policy_dq.models import Rule, Violation


def validate_range(records: list[dict], rule: Rule) -> list[Violation]:
    """Numeric field value must fall within [min, max] inclusive."""
    violations: list[Violation] = []

    # ✅ Validate min/max presence
    if "min" not in rule.params or "max" not in rule.params:
        raise PolicyDQError(
            f"Range rule for field '{rule.field}' must include 'min' and 'max'."
        )

    # ✅ Validate numeric bounds
    try:
        min_val = float(rule.params["min"])
        max_val = float(rule.params["max"])
    except (ValueError, TypeError):
        raise PolicyDQError(
            f"Invalid min/max values in range rule for field '{rule.field}'."
        )

    # ✅ Validate logical order
    if min_val > max_val:
        raise PolicyDQError(
            f"Invalid range for field '{rule.field}': min > max."
        )

    for idx, row in enumerate(records):
        if rule.field not in row:
            continue  # handled by required validator

        raw_value = row[rule.field]

        try:
            value = float(raw_value)
        except (ValueError, TypeError):
            violations.append(
                Violation(
                    rule_type=rule.rule_type,
                    field=rule.field,
                    row_index=idx,
                    message=f"Field '{rule.field}' value '{raw_value}' is not numeric.",
                    severity=rule.severity,
                )
            )
            continue

        if not (min_val <= value <= max_val):
            violations.append(
                Violation(
                    rule_type=rule.rule_type,
                    field=rule.field,
                    row_index=idx,
                    message=(
                        f"Field '{rule.field}' value {value} is out of range "
                        f"[{min_val}, {max_val}]."
                    ),
                    severity=rule.severity,
                )
            )

    return violations