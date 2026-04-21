"""Unit tests for the rule loader."""

import json
import pytest

from policy_dq import PolicyDQError
from policy_dq.rules.loader import load_rule_file


def _write_rules(tmp_path, payload: dict) -> str:
    f = tmp_path / "rules.json"
    f.write_text(json.dumps(payload), encoding="utf-8")
    return str(f)


def test_load_valid_rule_file(tmp_path):
    path = _write_rules(tmp_path, {
        "rules": [{"field": "email", "type": "required"}]
    })
    rule_set = load_rule_file(path)
    assert len(rule_set.rules) == 1
    assert rule_set.rules[0].rule_type == "required"
    assert rule_set.rules[0].field == "email"


def test_missing_required_field_in_rule(tmp_path):
    # 'type' rule requires 'data_type' field
    path = _write_rules(tmp_path, {
        "rules": [{"field": "age", "type": "type"}]  # missing data_type
    })
    with pytest.raises(PolicyDQError, match="missing required field 'data_type'"):
        load_rule_file(path)


def test_unknown_rule_type(tmp_path):
    path = _write_rules(tmp_path, {
        "rules": [{"field": "age", "type": "nonexistent"}]
    })
    with pytest.raises(PolicyDQError, match="Unknown rule type 'nonexistent'"):
        load_rule_file(path)


def test_rules_not_a_list(tmp_path):
    path = _write_rules(tmp_path, {"rules": "not-a-list"})
    with pytest.raises(PolicyDQError, match="'rules' must be a list"):
        load_rule_file(path)
