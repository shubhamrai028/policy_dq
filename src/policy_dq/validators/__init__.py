"""Validation engine — orchestrates all validators and returns a ValidationResult."""

from __future__ import annotations

from datetime import datetime, timezone

from policy_dq import PolicyDQError
from policy_dq.models import RuleSet, SeverityLevel, ValidationResult, Violation
from policy_dq.validators.cross_field import validate_cross_field
from policy_dq.validators.range_check import validate_range
from policy_dq.validators.regex_check import validate_regex
from policy_dq.validators.required import validate_required
from policy_dq.validators.type_check import validate_type
from policy_dq.validators.unique_check import validate_unique

_SEVERITY_ORDER = {"warning": 0, "error": 1}

_VALIDATOR_MAP = {
    "required": validate_required,
    "type": validate_type,
    "regex": validate_regex,
    "range": validate_range,
    "unique": validate_unique,
    "cross_field": validate_cross_field,
}


def validate(
    records: list[dict],
    rule_set: RuleSet,
    dataset_path: str,
    severity_threshold: SeverityLevel = "error",
) -> ValidationResult:
    """Apply every rule in rule_set to records and return a ValidationResult."""

    if severity_threshold not in _SEVERITY_ORDER:
        raise PolicyDQError(
            f"Invalid severity threshold '{severity_threshold}'."
        )

    all_violations: list[Violation] = []

    for rule in rule_set.rules:
        validator = _VALIDATOR_MAP.get(rule.rule_type)
        if not validator:
            raise PolicyDQError(
                f"No validator found for rule type '{rule.rule_type}'."
            )

        all_violations.extend(validator(records, rule))

    # ✅ Deterministic sorting
    all_violations.sort(key=lambda v: (v.row_index, v.field))

    threshold_level = _SEVERITY_ORDER[severity_threshold]

    passed = not any(
        _SEVERITY_ORDER[v.severity] >= threshold_level
        for v in all_violations
    )

    return ValidationResult(
        dataset_path=dataset_path,
        rule_sources=rule_set.source.split(", "),
        total_rows=len(records),
        violations=all_violations,
        timestamp=datetime.now(timezone.utc).isoformat(),
        passed=passed,
    )