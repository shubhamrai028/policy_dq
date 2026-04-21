"""Unit tests for individual validators."""

import pytest

from policy_dq.models import Rule
from policy_dq.validators.required import validate_required
from policy_dq.validators.type_check import validate_type
from policy_dq.validators.range_check import validate_range


# ---------------------------------------------------------------------------
# Required validator
# ---------------------------------------------------------------------------

def test_required_missing_field():
    rule = Rule(field="email", rule_type="required")
    records = [{"name": "Alice"}]  # email absent
    violations = validate_required(records, rule)
    assert len(violations) == 1
    assert violations[0].field == "email"
    assert violations[0].row_index == 0


def test_required_empty_string():
    rule = Rule(field="email", rule_type="required")
    records = [{"email": "   "}]  # whitespace only
    violations = validate_required(records, rule)
    assert len(violations) == 1


def test_required_valid_value():
    rule = Rule(field="email", rule_type="required")
    records = [{"email": "alice@example.com"}]
    violations = validate_required(records, rule)
    assert violations == []


# ---------------------------------------------------------------------------
# Type validator
# ---------------------------------------------------------------------------

def test_type_invalid_integer():
    rule = Rule(field="age", rule_type="type", params={"data_type": "integer"})
    records = [{"age": "not-a-number"}]
    violations = validate_type(records, rule)
    assert len(violations) == 1
    assert "not a valid integer" in violations[0].message


def test_type_valid_integer():
    rule = Rule(field="age", rule_type="type", params={"data_type": "integer"})
    records = [{"age": "42"}]
    violations = validate_type(records, rule)
    assert violations == []


# ---------------------------------------------------------------------------
# Range validator
# ---------------------------------------------------------------------------

def test_range_value_out_of_range():
    rule = Rule(field="age", rule_type="range", params={"min": 18, "max": 99})
    records = [{"age": "150"}]
    violations = validate_range(records, rule)
    assert len(violations) == 1
    assert "out of range" in violations[0].message


def test_range_non_numeric_value():
    rule = Rule(field="age", rule_type="range", params={"min": 18, "max": 99})
    records = [{"age": "old"}]
    violations = validate_range(records, rule)
    assert len(violations) == 1
    assert "not numeric" in violations[0].message


def test_range_valid_value():
    rule = Rule(field="age", rule_type="range", params={"min": 18, "max": 99})
    records = [{"age": "25"}]
    violations = validate_range(records, rule)
    assert violations == []
