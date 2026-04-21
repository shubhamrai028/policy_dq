"""Type validator."""

from __future__ import annotations

from policy_dq import PolicyDQError
from policy_dq.models import Rule, Violation

_TYPE_COERCIONS: dict[str, type] = {
    "string": str,
    "integer": int,
    "float": float,
    "boolean": bool,
}


def validate_type(records: list[dict], rule: Rule) -> list[Violation]:
    """Field value must be coercible to the declared data_type."""
    violations: list[Violation] = []
    expected = rule.params.get("data_type", "")

    if expected not in _TYPE_COERCIONS:
        raise PolicyDQError(
            f"Unsupported data_type '{expected}' in type rule for field '{rule.field}'."
        )

    coerce = _TYPE_COERCIONS[expected]

    for idx, row in enumerate(records):
        if rule.field not in row:
            continue  # handled by required validator

        value = row[rule.field]

        try:
            if expected == "boolean":
                if str(value).strip().lower() not in {"true", "false", "1", "0"}:
                    raise ValueError
            else:
                coerce(value)
        except (ValueError, TypeError):
            violations.append(
                Violation(
                    rule_type=rule.rule_type,
                    field=rule.field,
                    row_index=idx,
                    message=f"Field '{rule.field}' value '{value}' is not a valid {expected}.",
                    severity=rule.severity,
                )
            )

    return violations