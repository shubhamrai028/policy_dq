"""Unit tests for CSV and JSON parsers."""

import json
import pytest

from policy_dq import PolicyDQError
from policy_dq.parsers.csv_parser import parse_csv
from policy_dq.parsers.json_parser import parse_json


# ---------------------------------------------------------------------------
# CSV Parser
# ---------------------------------------------------------------------------

def test_csv_valid(tmp_path):
    f = tmp_path / "data.csv"
    f.write_text("name,age\nAlice,30\nBob,25\n", encoding="utf-8")
    records = parse_csv(str(f))
    assert records == [{"name": "Alice", "age": "30"}, {"name": "Bob", "age": "25"}]


def test_csv_file_not_found(tmp_path):
    with pytest.raises(PolicyDQError, match="File not found"):
        parse_csv(str(tmp_path / "missing.csv"))


def test_csv_duplicate_headers(tmp_path):
    f = tmp_path / "data.csv"
    f.write_text("name,age,name\nAlice,30,Alice\n", encoding="utf-8")
    with pytest.raises(PolicyDQError, match="Duplicate column headers"):
        parse_csv(str(f))


# ---------------------------------------------------------------------------
# JSON Parser
# ---------------------------------------------------------------------------

def test_json_valid_array(tmp_path):
    f = tmp_path / "data.json"
    f.write_text(json.dumps([{"id": 1}, {"id": 2}]), encoding="utf-8")
    records = parse_json(str(f))
    assert records == [{"id": 1}, {"id": 2}]


def test_json_valid_object_single_array_field(tmp_path):
    f = tmp_path / "data.json"
    f.write_text(json.dumps({"records": [{"id": 1}, {"id": 2}]}), encoding="utf-8")
    records = parse_json(str(f))
    assert records == [{"id": 1}, {"id": 2}]


def test_json_invalid_syntax(tmp_path):
    f = tmp_path / "data.json"
    f.write_text("{not valid json", encoding="utf-8")
    with pytest.raises(PolicyDQError, match="Invalid JSON"):
        parse_json(str(f))
