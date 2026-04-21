"""Rule file loader — loads and merges RuleSets from local YAML/JSON files."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

from policy_dq import PolicyDQError
from policy_dq.models import Rule, RuleSet

SUPPORTED_TYPES = {"required", "type", "regex", "range", "unique", "cross_field"}

# Fields required per rule type (beyond "type" itself)
REQUIRED_FIELDS: dict[str, list[str]] = {
    "required": ["field"],
    "type": ["field", "data_type"],
    "regex": ["field", "pattern"],
    "range": ["field", "min", "max"],
    "unique": ["field"],
    "cross_field": ["field", "operator", "compare_to"],
}


def load_rule_file(path: str) -> RuleSet:
    """Load a YAML or JSON rule file and return a RuleSet."""
    file = Path(path)
    if not file.exists():
        raise PolicyDQError(f"Rule file not found: '{path}'.")

    try:
        text = file.read_text(encoding="utf-8")
        data = (
            yaml.safe_load(text)
            if file.suffix in {".yaml", ".yml"}
            else json.loads(text)
        )
    except (yaml.YAMLError, json.JSONDecodeError) as exc:
        raise PolicyDQError(f"Invalid format in rule file '{path}': {exc}") from exc
    except (OSError, UnicodeDecodeError) as exc:
        raise PolicyDQError(f"Cannot read rule file '{path}': {exc}") from exc

    return load_rule_set_from_dict(data, source=path)


def load_rule_set_from_dict(data: dict[str, Any], source: str) -> RuleSet:
    """Parse a rule payload dict into a RuleSet. Shared with the MCP client."""

    # ✅ Validate top-level structure
    if not isinstance(data, dict):
        raise PolicyDQError(
            f"Invalid rule file structure in '{source}': expected object."
        )

    raw_rules = data.get("rules", [])

    # ✅ Validate rules list
    if not isinstance(raw_rules, list):
        raise PolicyDQError(f"'rules' must be a list in '{source}'.")

    rules: list[Rule] = []

    for i, raw in enumerate(raw_rules):
        if not isinstance(raw, dict):
            raise PolicyDQError(
                f"Rule at index {i} in '{source}' must be an object."
            )

        rule_type = raw.get("type")
        if not rule_type:
            raise PolicyDQError(
                f"Rule at index {i} in '{source}' is missing 'type'."
            )

        if rule_type not in SUPPORTED_TYPES:
            raise PolicyDQError(
                f"Unknown rule type '{rule_type}' at index {i} in '{source}'. "
                f"Supported types: {sorted(SUPPORTED_TYPES)}."
            )

        # ✅ Validate required fields
        for required_field in REQUIRED_FIELDS[rule_type]:
            if required_field not in raw:
                raise PolicyDQError(
                    f"Rule at index {i} in '{source}' (type '{rule_type}') "
                    f"is missing required field '{required_field}'."
                )

        # ✅ Validate severity
        severity = raw.get("severity", "error")
        if severity not in {"error", "warning"}:
            raise PolicyDQError(
                f"Invalid severity '{severity}' at index {i} in '{source}'."
            )

        # ✅ Extract params (everything except core fields)
        params = {
            k: v for k, v in raw.items()
            if k not in {"field", "type", "severity"}
        }

        # ✅ Create Rule object (FIXED)
        rules.append(
            Rule(
                field=raw["field"],
                rule_type=rule_type,
                params=params,
                severity=severity,
            )
        )

    return RuleSet(source=source, rules=rules)


def merge_rule_sets(sets: list[RuleSet]) -> RuleSet:
    """Merge multiple RuleSets into one, preserving order."""
    merged_rules = [rule for rs in sets for rule in rs.rules]
    merged_source = ", ".join(rs.source for rs in sets)
    return RuleSet(source=merged_source, rules=merged_rules)